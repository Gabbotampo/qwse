"""Offline analysis of the Qwen3 byte-level BPE vocabulary stored in the GGUF.

For each token: decode GPT-2 byte-level symbols back to bytes, try UTF-8, classify by Unicode script.
Outputs counts per script, per ID-range decile (BPE ids follow merge order, a rough proxy of corpus
frequency), and lists of the token-id sets that a future vocabulary experiment could target.

Nothing is modified: the script only reads metadata.
  python analysis/languages/tokenizer_analysis.py models/original/qwen3-8b-uncensored-Q4_K_M.gguf
"""

from __future__ import annotations

import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_tools import GGUFModel  # noqa: E402


def bytes_to_unicode() -> dict[int, str]:
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, (chr(c) for c in cs)))


U2B = {v: k for k, v in bytes_to_unicode().items()}

ITALIAN_ACCENTS = set("àèéìíîòóùúÀÈÉÌÒÙ")


def char_script(ch: str) -> str:
    if ch.isascii():
        if ch.isalpha():
            return "latin_ascii"
        if ch.isdigit():
            return "digit"
        if ch.isspace():
            return "space"
        return "ascii_symbol"
    name = unicodedata.name(ch, "")
    for key, script in (("CJK", "han"), ("HIRAGANA", "kana"), ("KATAKANA", "kana"), ("HANGUL", "hangul"),
                        ("CYRILLIC", "cyrillic"), ("ARABIC", "arabic"), ("THAI", "thai"), ("DEVANAGARI", "indic"),
                        ("BENGALI", "indic"), ("TAMIL", "indic"), ("HEBREW", "hebrew"), ("GREEK", "greek"),
                        ("LATIN", "latin_ext"), ("FULLWIDTH", "fullwidth"), ("IDEOGRAPHIC", "cjk_punct"),
                        ("HALFWIDTH", "fullwidth")):
        if key in name:
            return script
    cat = unicodedata.category(ch)
    if cat.startswith("S") and ord(ch) >= 0x1F000:
        return "emoji"
    if cat.startswith(("P", "S", "Z")):
        return "other_symbol"
    return "other"


def classify(tok: str, ttype: int) -> tuple[str, str]:
    if ttype != 1:  # 1 = NORMAL; 3 = CONTROL, 4 = USER_DEFINED
        return "special", tok
    try:
        raw = bytes(U2B[c] for c in tok)
    except KeyError:
        return "unmapped", tok
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return "partial_utf8", raw.hex()
    scripts = Counter(char_script(c) for c in text)
    letters = {s: n for s, n in scripts.items() if s not in ("space", "ascii_symbol", "digit", "other_symbol")}
    if not letters:
        if scripts.keys() <= {"space"}:
            return "whitespace", text
        if "digit" in scripts and scripts.keys() <= {"digit", "space"}:
            return "digit", text
        return "symbol_code", text
    if len(letters) > 1 and "latin_ascii" in letters and "latin_ext" in letters:
        return "latin_ext", text
    return max(letters, key=letters.get), text


def main(path: str) -> None:
    m = GGUFModel(path)
    tokens, types = m.tokens(), m.token_types()
    n = len(tokens)
    counts = Counter()
    deciles = defaultdict(Counter)
    ids = defaultdict(list)
    italian_accent_tokens = 0
    for i, (tok, tt) in enumerate(zip(tokens, types)):
        cls, text = classify(tok, int(tt))
        counts[cls] += 1
        deciles[min(9, i * 10 // n)][cls] += 1
        ids[cls].append(i)
        if cls == "latin_ext" and any(c in ITALIAN_ACCENTS for c in text):
            italian_accent_tokens += 1
    out = {
        "n_vocab": n,
        "n_merges": len(m.meta("tokenizer.ggml.merges") or []),
        "token_type_counts": dict(Counter(int(t) for t in types)),
        "class_counts": dict(counts.most_common()),
        "class_share": {k: round(v / n, 4) for k, v in counts.most_common()},
        "deciles": {d: dict(c.most_common()) for d, c in sorted(deciles.items())},
        "latin_ext_tokens_with_italian_accents": italian_accent_tokens,
        "special_tokens": [(i, tokens[i]) for i in ids["special"]],
        "id_ranges": {k: [min(v), max(v)] for k, v in ids.items()},
    }
    dest = ROOT / "analysis" / "languages" / "tokenizer_analysis.json"
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (ROOT / "analysis" / "languages" / "token_ids_by_class.json").write_text(json.dumps(ids))
    print(json.dumps({k: out[k] for k in ("n_vocab", "n_merges", "token_type_counts", "class_counts",
                                          "latin_ext_tokens_with_italian_accents")}, indent=1, ensure_ascii=False))
    for d, c in out["deciles"].items():
        top = ", ".join(f"{k}={v}" for k, v in list(c.items())[:6])
        print(f"decile {d} (ids {d * n // 10}-{(d + 1) * n // 10 - 1}): {top}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "models/original/qwen3-8b-uncensored-Q4_K_M.gguf"))
