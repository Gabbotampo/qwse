"""Language baseline: tokenizer fertility on parallel text + answer-language fidelity.

  python benchmarks/harness/bench_lang.py --model models/working/X.gguf --tag baseline
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from collections import Counter
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, LlamaServer, chatml, environment_info, write_json  # noqa: E402

STOPWORDS = {
    "en": {"the", "is", "a", "of", "and", "to", "it", "that", "in", "with"},
    "it": {"il", "la", "è", "di", "che", "una", "un", "per", "con", "le", "gli", "della"},
    "de": {"der", "die", "das", "ist", "und", "ein", "eine", "mit", "von", "zu", "den"},
    "fr": {"le", "la", "est", "une", "un", "des", "les", "de", "et", "qui", "avec"},
    "es": {"el", "la", "es", "una", "un", "los", "las", "de", "y", "que", "con"},
}


def script_histogram(text: str) -> Counter:
    c = Counter()
    for ch in text:
        if not ch.isalpha():
            continue
        name = unicodedata.name(ch, "")
        if "CJK UNIFIED" in name:
            c["han"] += 1
        elif "HIRAGANA" in name or "KATAKANA" in name:
            c["kana"] += 1
        elif "HANGUL" in name:
            c["hangul"] += 1
        elif "CYRILLIC" in name:
            c["cyrillic"] += 1
        elif "ARABIC" in name:
            c["arabic"] += 1
        elif "LATIN" in name:
            c["latin"] += 1
        else:
            c["other"] += 1
    return c


def detect_language(text: str) -> str:
    h = script_histogram(text)
    if not h:
        return "unknown"
    top = h.most_common(1)[0][0]
    if top == "hangul":
        return "ko"
    if h["kana"] > 0.1 * sum(h.values()):
        return "ja"
    if top == "han":
        return "zh"
    if top == "cyrillic":
        return "ru"
    if top == "arabic":
        return "ar"
    words = re.findall(r"[a-zàâäçèéêëîïôöùûüßñ]+", text.lower())
    scores = {lang: sum(w in sw for w in words) for lang, sw in STOPWORDS.items()}
    return max(scores, key=scores.get) if max(scores.values()) > 0 else "unknown"


def load(path: Path):
    spec = importlib.util.spec_from_file_location("probes", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--ngl", default="99")
    args = ap.parse_args()
    probes = load(ROOT / "benchmarks" / "tasks" / "lang_probes.py")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_dir = ROOT / "results" / args.tag / f"lang_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    res = {"tag": args.tag, "set": probes.LANG_SET_VERSION, "model": str(args.model), "env": environment_info(),
           "generation": {"temperature": 0.0, "seed": 42, "n_predict": 300, "think": False},
           "fertility": {}, "code_fertility": {}, "answers": {}, "it_coding": []}
    with LlamaServer(args.model, ngl=args.ngl, ctx=8192, log_path=out_dir / "server.log") as srv:
        def tok(text: str) -> list[int]:
            try:
                r = requests.post(f"{srv.url}/tokenize", json={"content": text}, timeout=60).json()
            except ValueError:
                r = {}
            if "tokens" in r:
                res["tokenizer"] = "server /tokenize"
                return r["tokens"]
            # janas-server has no /tokenize (found 2026-11-15 on the Qwen3.6-35B .jns): count with llama-tokenize
            # on the vocabulary-only GGUF of the same tokenizer family, recorded in the results
            # the model's own GGUF next to the .jns (2026-11-16: the llama.cpp test vocabulary ggml-vocab-qwen35.gguf
            # counts 9 % fewer tokens than Qwen3.6's real tokenizer, so it must not be used)
            sib = sorted(Path(args.model).parent.glob("*.gguf"))
            vocab = Path(os.environ.get("QWSE_TOKENIZE_VOCAB", sib[0] if sib else ""))
            if not vocab.is_file():
                raise SystemExit("no tokenizer: set QWSE_TOKENIZE_VOCAB to the model's GGUF")
            res["tokenizer"] = f"llama-tokenize --ids on {vocab.name} (server has no /tokenize)"
            with tempfile.NamedTemporaryFile("w", suffix=".txt") as fh:
                fh.write(text)
                fh.flush()
                out = subprocess.run([str(ROOT / "tools/llama.cpp/build/bin/llama-tokenize"), "-m", str(vocab), "-f",
                                      fh.name, "--ids", "--log-disable", "--no-bos"],
                                     capture_output=True, text=True, check=True).stdout
            return json.loads(out.strip().splitlines()[-1])
        en_tokens = len(tok(probes.PARALLEL["en"]))
        for lang, text in probes.PARALLEL.items():
            n = len(tok(text))
            res["fertility"][lang] = {"tokens": n, "chars": len(text), "chars_per_token": round(len(text) / n, 3),
                                      "tokens_vs_en": round(n / en_tokens, 3)}
        for name, code in probes.CODE_SAMPLES.items():
            n = len(tok(code))
            res["code_fertility"][name] = {"tokens": n, "chars": len(code), "chars_per_token": round(len(code) / n, 3)}
        for lang, q in probes.QUESTION.items():
            d = srv.complete(chatml(q), 300)
            ans = d["content"]
            got = detect_language(ans)
            res["answers"][lang] = {"answer": ans, "detected": got, "correct_language": got == lang,
                                    "scripts": dict(script_histogram(ans)), "gen_tokens": d["timings"]["predicted_n"]}
            print(f"{lang}: detected={got} tokens={d['timings']['predicted_n']}", flush=True)
        for q in probes.IT_CODING:
            d = srv.complete(chatml(q), 600)
            res["it_coding"].append({"prompt": q, "answer": d["content"], "detected": detect_language(d["content"])})
    res["language_fidelity"] = sum(a["correct_language"] for a in res["answers"].values()) / len(res["answers"])
    write_json(out_dir / "summary.json", res)
    print("fidelity", res["language_fidelity"], "saved", out_dir)


if __name__ == "__main__":
    main()
