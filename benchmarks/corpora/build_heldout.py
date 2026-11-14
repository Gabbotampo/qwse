"""Held-out corpora "nll-heldout-v1": ja/ko/zh man pages, never used to select neurons (E4 used gettext ui_*).
Out-of-sample check for E5 (language-specific neuron ablation).

  python benchmarks/corpora/build_heldout.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_corpora import man_text_v2  # noqa: E402

OUT = Path(__file__).resolve().parent / "nll-heldout-v1"
BUDGET = 30_000  # chars; CJK ~1.4 chars/token -> ~20k tokens, enough for 8 chunks of 1024


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"set": "nll-heldout-v1", "corpora": {}}
    for lang, loc in (("ja", "ja"), ("ko", "ko"), ("zh", "zh_CN")):
        files = sorted(Path(f"/usr/share/man/{loc}").glob("man*/*"))
        parts, used, total = [], [], 0
        for f in files:
            try:
                t = man_text_v2(f).strip()[:5000]
            except Exception:  # noqa: BLE001 - skip pages groff cannot render
                continue
            if len(t) < 800:
                continue
            parts.append(t); used.append(str(f)); total += len(t)
            if total >= BUDGET:
                break
        text = "\n\n".join(parts)[:BUDGET]
        name = f"docs_{lang}"
        (OUT / f"{name}.txt").write_text(text)
        manifest["corpora"][name] = {"chars": len(text), "sha256": hashlib.sha256(text.encode()).hexdigest(),
                                     "n_sources": len(used), "sources": used}
        print(name, len(text), "chars from", len(used), "pages")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
