"""Calibration text for imatrix (E10), DISJOINT from the nll-v1 evaluation sources: same kinds of code and
technical prose, different files. Mix: ~70 % code (python, c, cpp, rust, java, ts, bash), ~30 % en/it prose.

  python benchmarks/corpora/build_calibration.py  ->  checkpoints/calibration/code_mix_v1.txt
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_corpora import CARGO, HOME, man_text_v2  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
used = {s for c in json.loads((ROOT / "benchmarks/corpora/nll-v1/manifest.json").read_text())["corpora"].values()
        for s in c["sources"]}


def pick(files, budget, reader=lambda p: Path(p).read_text(errors="replace"), per_file=3000):
    out, total = [], 0
    for f in files:
        if str(f) in used:
            continue
        try:
            t = reader(f).strip()[:per_file]
        except Exception:  # noqa: BLE001
            continue
        if len(t) < 1000:
            continue
        out.append(t); total += len(t)
        if total >= budget:
            break
    return out


def main() -> None:
    parts = []
    parts += pick(sorted(Path("/usr/lib/python3.14").glob("*.py"), reverse=True), 60_000)
    parts += pick(sorted(CARGO.glob("*/src/**/*.c"), reverse=True), 40_000)
    parts += pick(sorted(Path("/usr/include/c++/16/bits").glob("*.tcc")), 40_000)
    parts += pick(sorted(CARGO.glob("*/src/**/*.rs"), reverse=True), 60_000)
    zf = zipfile.ZipFile(sorted((HOME / ".gradle/jdks").glob("*/lib/src.zip"))[0])
    java = sorted(n for n in zf.namelist() if n.startswith("java.base/java/io/") and n.endswith(".java"))
    parts += pick(java, 40_000, lambda n: zf.read(n).decode("utf-8", "replace"))
    ts = sorted(p for p in (HOME / ".npm-global/lib/node_modules").rglob("*.ts") if not p.name.endswith(".d.ts"))
    parts += pick(ts[::-1], 40_000)
    parts += pick(sorted(Path("/usr/share/man/man8").glob("*.8*")), 60_000, man_text_v2)
    parts += pick(sorted(Path("/usr/share/man/it").glob("man[58]/*")), 40_000, man_text_v2)
    import random
    random.Random(0).shuffle(parts)  # interleave domains: imatrix reads only the first N chunks
    out = ROOT / "checkpoints/calibration/code_mix_v1.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n\n".join(parts))
    print(out, len("\n\n".join(parts)), "chars,", len(parts), "pieces")


if __name__ == "__main__":
    main()
