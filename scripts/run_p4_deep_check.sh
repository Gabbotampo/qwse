#!/usr/bin/env bash
# Phase 4, freeze part C, first item (2026-11-14): deep READ-ONLY check of the real Qwen3.6-35B-A3B Q4_K_M before any
# pruning: sha256 against the download record and every Q4_K/Q5_K/Q6_K expert block scale finite. Writes only the
# report analysis/phase4/real_q4km_deep_check.json. Waits for queue 7 (composites) so it never competes with a run.
# Launch: systemd-run --user --unit=qwse-p4deep --collect -p MemoryMax=6G scripts/run_p4_deep_check.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p3q7; do sleep 300; done
scripts/wait_idle.sh
G=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf
echo "== deep check $(date '+%F %T')"
nice -n 10 python3 - "$G" <<'PY'
import json, sys, time
from pathlib import Path
sys.path.insert(0, "phase4")
from qwse_p4.gguf_prune import check_source
src = Path(sys.argv[1])
t0 = time.time()
r = check_source(src, deep=True, expected_sha256="17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5")
r = {"file": str(src), "bytes": src.stat().st_size, "evidence_level": "F (full checkpoint, read-only)",
     "seconds": round(time.time() - t0, 1), "date": time.strftime("%F %T"), **r}
Path("analysis/phase4/real_q4km_deep_check.json").write_text(json.dumps(r, indent=1, default=str))
print(json.dumps({k: v for k, v in r.items() if k not in ("per_layer",)}, indent=1, default=str)[:3000])
PY
echo "deep check done $(date '+%F %T')"
