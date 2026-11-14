#!/usr/bin/env bash
# Phase 3 / E17b: apply the PRE-REGISTERED rule (claude.md P3-E17) to the DEV screening, then ONE held-out validation
# of the winner with the E16 protocol, plus agent-v1 (seeds 1-2). Waits for qwse-p3q4 (agent seed 2 + SAE).
# Launch: systemd-run --user --unit=qwse-p3e17b --collect scripts/run_p3_e17_validate.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active -q qwse-p3q3 || systemctl --user is-active -q qwse-p3q4; do sleep 60; done
WIN=$(python3 - <<'PY'
import glob, json
def q(tag):
    f = sorted(glob.glob(f"results/{tag}/quality_*/summary.json"))
    if not f: return None
    s = json.load(open(f[-1])); n = len(s["tasks"]); a = s["aggregate"]
    return round(a["exec_pass_rate"] * n), a["total_gen_tokens"] / n
def ppl(tag):
    f = sorted(glob.glob(f"results/{tag}/nll_*/summary.json"))
    return {c: v["mean_ppl_q"]["value"] for c, v in json.load(open(f[-1]))["corpora"].items()} if f else {}
cands = []
for lam in ("0.15", "0.3", "0.4"):
    t = f"e17_deepseek_lam{lam}"
    sc, he, p = q("screen_" + t), q("he_" + t), ppl(t)
    if not sc or not he or not p:
        continue
    ok = p.get("ui_zh", 99) <= 15.49 and p.get("docs_it", 99) <= 5.28 and he[0] >= 31
    print(f"# lam {lam}: screen {sc[0]}/25 ({sc[1]:.0f} tok), HE dev {he[0]}/41, zh {p.get('ui_zh'):.3f}, it {p.get('docs_it'):.3f}, constraints {'ok' if ok else 'FAIL'}", flush=True)
    if ok:
        cands.append((sc[0], he[0], -sc[1], lam))
print(max(cands)[3] if cands else "none")
PY
)
echo "$WIN" | sed -n '/^#/p'
LAM=$(echo "$WIN" | tail -1)
echo "E17 winner by the pre-registered rule: lam=$LAM"
[ "$LAM" = "none" ] && { echo "no lambda satisfies the constraints: E16 stays"; exit 0; }
M=models/experimental/e17_deepseek_lam$LAM/model.gguf
T=e17_lam$LAM
export QWSE_LLAMA_BIN=local
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $M --tag ${T}_think8k --think --temperature 0.6 --seed $s --n-predict 8192 --kind exec; done
python benchmarks/harness/bench_quality.py --model $M --tag v2_$T --tasks benchmarks/tasks/coding_tasks_v2.py
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $M --tag v2_${T}_sampled --tasks benchmarks/tasks/coding_tasks_v2.py --kind exec --temperature 0.6 --seed $s; done
python benchmarks/harness/bench_quality.py --model $M --tag he_held_$T --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
python benchmarks/harness/bench_lang.py --model $M --tag lang_$T
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
for s in 1 2; do python benchmarks/agent/harness.py --model $M --tag agent_$T --seed $s; done
python benchmarks/agent/analyze.py agent_$T agent_e16 agent_orig --seeds 1 2
echo "e17b done $(date '+%F %T')"
