#!/usr/bin/env bash
# Phase 4 T0-a follow-up (2026-11-16), inside the T0-a authorisation:
# 1) diagnose why ctx32k-dev got HTTP 400 from janas-server: send the frozen d10 prompt with the frozen
#    max_tokens 2048 and with max_tokens 16, and save Janas's error body. Diagnosis only: nothing is scored, and
#    the frozen protocol is not changed.
# 2) repeat the 4k speed measurement, which ran without the idle wait the frozen protocol requires
#    (deviation of run_p4_t0a_baseline.sh: wait_idle.sh was run once at the start, not before each speed run).
# Each step waits for queue T0-a to end and for an idle machine.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p4t0a; do sleep 120; done
export QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
M=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
O=results/t0a_q36_35b
scripts/wait_idle.sh
echo "== ctx32k diagnosis $(date '+%F %T')"
python3 - <<'PY' > $O/ctx32k_diagnosis.json
import importlib.util, json, sys, requests
sys.path.insert(0, "benchmarks/harness")
from common import LlamaServer, chatml
s = importlib.util.spec_from_file_location("c", "benchmarks/tasks/ctx32k_dev.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
t = m.TASKS[0]
out = {"item": t["id"], "prompt_chars": len(t["prompt"])}
with LlamaServer("models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns", ngl="99", ctx=32768) as srv:
    for mt in (2048, 16):
        r = requests.post(f"{srv.url}/v1/completions", json={"model": "qwse", "prompt": chatml(t["prompt"]),
                          "max_tokens": mt, "temperature": 0.0, "seed": 42}, timeout=3600)
        rec = {"status": r.status_code, "body": r.text[:2000]}
        if r.ok:
            u = r.json().get("usage", {})
            rec = {"status": r.status_code, "prompt_tokens": u.get("prompt_tokens"),
                   "completion_tokens": u.get("completion_tokens")}
        out[f"max_tokens_{mt}"] = rec
print(json.dumps(out, indent=1))
PY
cat $O/ctx32k_diagnosis.json
scripts/wait_idle.sh
echo "== speed_4096 repeat $(date '+%F %T')"
python scripts/t0a_measure.py speed_4096_repeat -- ~/janas/bin/x86_64-linux/janas-bench $M --prompt 4096 --gen 128 \
  --ctx 32768 --rounds 5 --no-npu > $O/speed_4096_repeat.txt 2>&1
tail -12 $O/speed_4096_repeat.txt
echo "t0a follow-up done $(date '+%F %T')"
