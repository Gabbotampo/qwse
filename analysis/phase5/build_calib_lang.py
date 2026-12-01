"""Phase 5 part B corpora: calib-lang-v1 (routing capture) and lang-dev-v1 (NLL screen), one text per language.

Same rules as calib-v1 (phase4/corpora/build_calib.py, whose helpers are reused): installed files only, every source
of nll-v1 / nll-heldout-v1 / calib-v1 excluded, 13-word contamination check against every benchmark text, the same
character budget per language, deterministic (sorted lists, fixed stride, no randomness).

- calib-lang-v1/<lang>.txt: 60k characters, from gettext catalogues and man pages; sources alternate between two
  halves (<lang>.A.txt, <lang>.B.txt) for the stability rule (a candidate must be selected by both halves).
- lang-dev-v1/<lang>.txt: 12k characters from other files of the same pools (disjoint from calib-lang-v1), for the
  NLL screen of the intended effect and of the random control.

Languages: candidates ja, ko, ar, he, hi, th; controls de, fr, es, pt (profiled, never removed).

  python analysis/phase5/build_calib_lang.py
"""
from __future__ import annotations

import glob
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4/corpora"))
import build_calib as bc  # noqa: E402

LANGS = {"ja": "candidate", "ko": "candidate", "ar": "candidate", "he": "candidate", "hi": "candidate",
         "th": "candidate", "de": "control", "fr": "control", "es": "control", "pt": "control"}
# script check: a text counts only if most of its letters are in the language's script (Latin for the controls)
SCRIPT = {"ja": ("぀", "ヿ"), "ko": ("가", "힯"), "ar": ("؀", "ۿ"), "he": ("֐", "׿"),
          "hi": ("ऀ", "ॿ"), "th": ("฀", "๿")}
CALIB, DEV = 60_000, 12_000
OUT_C, OUT_D = ROOT / "analysis/phase5/corpora/calib-lang-v1", ROOT / "analysis/phase5/corpora/lang-dev-v1"


def in_script(lang: str, text: str) -> bool:
    if lang not in SCRIPT:
        letters = [c for c in text if c.isalpha()]
        return len(letters) > 150 and sum(c.isascii() or c in "äöüßàâçéèêëîïôûùüÿñáíóúãõ" for c in letters) > 0.9 * len(letters)
    lo, hi = SCRIPT[lang]
    return sum(lo <= c <= hi for c in text) > 100


def calib_v1_sources() -> set[str]:
    m = json.loads((ROOT / "phase4/corpora/calib-v1/manifest.json").read_text())
    return {s["path"] for c in m["categories"].values() for s in c.get("sources", [])}


def main() -> int:
    ex = bc.excluded_paths() | calib_v1_sources()
    bench = bc.bench_ngrams()
    OUT_C.mkdir(parents=True, exist_ok=True); OUT_D.mkdir(parents=True, exist_ok=True)
    man = {"set": "calib-lang-v1 + lang-dev-v1", "ngram_check": bc.NGRAM, "budget_chars": {"calib": CALIB, "dev": DEV},
           "languages": {}}
    for lang, role in LANGS.items():
        pats = [f"/usr/share/locale/{lang}/LC_MESSAGES/*.mo", f"/usr/share/man/{lang}/man*/*.gz",
                f"/usr/share/man/{lang}.UTF-8/man*/*.gz"]
        files = sorted({f for p in pats for f in glob.glob(p) if Path(f).is_file()})
        files = [f for f in files if f not in ex and Path(f).name not in ex]
        calib, halves, dev, used, dropped = [], {"A": [], "B": []}, [], {"calib": [], "dev": []}, 0
        nc = nd = 0
        for i, f in enumerate(files):           # even positions feed calib, odd positions feed dev: disjoint by file
            want = "calib" if i % 2 == 0 else "dev"
            if (want == "calib" and nc >= CALIB) or (want == "dev" and nd >= DEV):
                continue
            t = bc.read_text(Path(f))[:bc.MAX_FILE]
            if len(t) < 200 or not in_script(lang, t):
                continue
            if bc.ngrams(t) & bench:
                dropped += 1
                continue
            rec = {"path": f, "sha256": hashlib.sha256(Path(f).read_bytes()).hexdigest(), "chars": len(t)}
            if want == "calib":
                calib.append(t); halves["A" if len(calib) % 2 else "B"].append(t); nc += len(t)
            else:
                dev.append(t); nd += len(t)
            used[want].append(rec)
            if nc >= CALIB and nd >= DEV:
                break
        texts = {f"{lang}.txt": "\n\n".join(calib), f"{lang}.A.txt": "\n\n".join(halves["A"]),
                 f"{lang}.B.txt": "\n\n".join(halves["B"])}
        for name, t in texts.items():
            (OUT_C / name).write_text(t)
        (OUT_D / f"{lang}.txt").write_text("\n\n".join(dev))
        man["languages"][lang] = {
            "role": role, "contaminated_dropped": dropped,
            "calib": {"chars": nc, "n_sources": len(used["calib"]), "full_budget": nc >= CALIB,
                      "sha256": {n: hashlib.sha256(t.encode()).hexdigest() for n, t in texts.items()},
                      "sources": used["calib"]},
            "dev": {"chars": nd, "n_sources": len(used["dev"]), "full_budget": nd >= DEV,
                    "sha256": hashlib.sha256("\n\n".join(dev).encode()).hexdigest(), "sources": used["dev"]}}
        print(f"{lang} {role:9s} calib {nc:6d} ({len(used['calib'])} files)  dev {nd:6d} ({len(used['dev'])})  "
              f"dropped {dropped}{'' if nc >= CALIB and nd >= DEV else '  BELOW BUDGET'}", flush=True)
    (OUT_C.parent / "manifest_lang.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
