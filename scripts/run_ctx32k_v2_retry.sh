#!/usr/bin/env bash
# ctx32k-dev-v2 baseline, second attempt (2026-11-16). The first attempt (22:02) stopped on the HARNESS's HTTP
# read timeout (1800 s per request, LlamaServer.complete default) during the first 29.7k-token item: prefill plus
# 2048 generated tokens took longer than 30 min. The frozen protocol (items, greedy, thinking off, n_predict 2048,
# context 32768, scoring) is unchanged; only the client timeout is raised to 7200 s, by a wrapper, so no frozen file
# changes. Queued after qwse-p4t1base (reason-dev-v1), never in parallel; waits for an idle machine.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p4t1base; do sleep 60; done
sha256sum -c --quiet FROZEN_ctx32k-dev-v2.sha256 || { echo "files differ from FROZEN_ctx32k-dev-v2.sha256"; exit 1; }
sha256sum -c --quiet models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256 || { echo "base model.jns differs"; exit 1; }
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8 QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
M=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
scripts/wait_idle.sh
python scripts/t0a_measure.py ctx32k_dev_v2_retry -- python - "$M" <<'PY'
import runpy, sys
sys.path.insert(0, "benchmarks/harness")
import common
d = list(common.LlamaServer.complete.__defaults__)        # (temperature, seed, timeout)
assert d[-1] == 1800, d
common.LlamaServer.complete.__defaults__ = (*d[:-1], 7200)
sys.argv = ["bench_quality.py", "--tasks", "benchmarks/tasks/ctx32k_dev_v2.py", "--model", sys.argv[1],
            "--tag", "t0a_q36_35b_ctx32k_v2", "--ctx", "32768", "--n-predict", "2048"]
runpy.run_path("benchmarks/harness/bench_quality.py", run_name="__main__")
PY
echo "ctx32k-dev-v2 retry done $(date '+%F %T')"
