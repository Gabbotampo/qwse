#!/usr/bin/env bash
# Phase 5 part B queue (docs/phase5/PHASE5_PARTB_PLAN.md): language-aware expert removal on the part A finalist.
# After D1: capture calib-lang-v1 on E18, select (rule a-e) + a random control of the same size, prune both from E18's
# GGUF, PPL screen (finalist, lang, control), then the acceptance rows on the lang variant if the screen passes.
set -uo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
log() { echo "[$(date '+%F %T')] $*"; }
P5LOG=${P5LOG:?part A log}; D1LOG=${D1LOG:?part D1 log}
until grep -qE "phase5 D1 done|D1: .*failed|D1: restored base differs" $D1LOG 2>/dev/null; do sleep 300; done
P=$QWSE_DATA/phase5; B=$P/partb; mkdir -p $B
J=$HOME/janas/bin/x86_64-linux
PY="env -u LD_LIBRARY_PATH python3"
E18SHA=c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6
scope() { systemd-run --user --scope -q -p MemoryMax=${MEM:-6G} -p MemorySwapMax=0 nice -n 10 "$@"; }
W=$ROOT/models/phase5/work.gguf
work() {  # GGUF -> NVMe copy with llama.cpp's header values (see part A), at $W
  rm -f $W; cp $1 $W && $PY analysis/phase5/gguf_header.py $W 41 1 >/dev/null
}
chosen=$(grep -oE "(r025|r0125) passes R1-R6: chosen" $P5LOG | cut -d' ' -f1)
KEEP=${chosen:+$P/capture/$chosen.json}; KEEP=${KEEP:-all}
FIN=${chosen:+$P/$chosen/model.gguf}; FIN=${FIN:-$P/e18/model.gguf}
FINJ=${chosen:+$ROOT/models/phase5/$chosen/model.jns}; FINJ=${FINJ:-$HOME/.local/share/janas/models/qwen3.6-QWSE-E18-35b-a3b.jns}
log "B: finalist ${chosen:-E18}, keep $KEEP"

if [ ! -f $B/lang.json ]; then
  if [ ! -f $B/capture/pt.B.npz ]; then
    work $P/e18/model.gguf || { log "B: working copy failed"; exit 1; }
    scope $PY analysis/phase5/lang_reap.py capture $W $B/capture > $B/capture.log 2>&1 || { log "B: capture failed: $(tail -c 300 $B/capture.log)"; rm -f $W; exit 1; }
    rm -f $W; log "B: capture done: $(grep -c '"chunk"' $B/capture.log) chunks"
  fi
  $PY analysis/phase5/lang_reap.py select $P/capture $B/capture $KEEP $B > $B/select.log 2>&1 || { log "B: select failed: $(tail -c 300 $B/select.log)"; exit 1; }
  log "B: select $(cat $B/select.log)"
fi
for t in lang ctl; do
  [ -f $B/$t/model.gguf ] && continue; mkdir -p $B/$t
  (cd phase4 && $PY -m qwse_p4.gguf_prune $P/e18/model.gguf $B/$t.json $B/$t/model.gguf.part) > $B/$t/prune.json 2>&1 \
    && mv $B/$t/model.gguf.part $B/$t/model.gguf || { log "B: $t prune failed: $(tail -c 300 $B/$t/prune.json)"; exit 1; }
done
for pair in fin:$FIN lang:$B/lang/model.gguf ctl:$B/ctl/model.gguf; do
  t=${pair%%:*}; g=${pair#*:}; [ -f results/phase5_ppl/b_$t.json ] && continue
  work $g && scope $PY analysis/phase5/lang_reap.py ppl $W b_$t > $B/ppl_$t.log 2>&1; rm -f $W
  [ -f results/phase5_ppl/b_$t.json ] || { log "B: ppl $t failed: $(tail -c 300 $B/ppl_$t.log)"; exit 1; }
done
verdict=$($PY - <<'PYV'
import json
r = {t: json.load(open(f"results/phase5_ppl/b_{t}.json"))["ppl"] for t in ("fin", "lang", "ctl")}
rel = lambda t, c: r[t][c] / r["fin"][c] - 1 if r[t].get(c) and r["fin"].get(c) else None
prot = {c: rel("lang", c) for c in ("it", "en", "zh", "code", "de", "fr", "es", "pt")}
cand = {c: (rel("lang", c), rel("ctl", c)) for c in ("ja", "ko", "ar", "he", "hi", "th")}
ok_prot = all(v is not None and v <= 0.02 for v in prot.values())
ok_eff = sum(1 for a, b in cand.values() if a is not None and b is not None and a > b) >= 4
print(json.dumps({"pass": ok_prot and ok_eff, "protected_rel": prot, "candidates_rel_lang_ctl": cand}))
PYV
)
log "B: screen $verdict"
echo "$verdict" | grep -q '"pass": true' || { log "B: screen not passed: no acceptance rows (negative result)"; log "phase5 B done"; exit 0; }

O=$ROOT/models/phase5/partb_lang; mkdir -p $O
if [ ! -f $O/model.jns ]; then
  MEM=6G scope $J/gguf2jns $B/lang/model.gguf $O/model.jns > $O/gguf2jns.log 2>&1 && $J/jns_check $O/model.jns --verify > $O/jns_check.log 2>&1 \
    || { log "B: conversion failed"; rm -f $O/model.jns; exit 1; }
  (cd $O && sha256sum model.jns > model.jns.sha256); log "B: JNS ok $(du -h $O/model.jns | cut -f1)"
fi
guard() { until [ "$($PY -c 'import sys; sys.path.insert(0,"scripts"); import rr1_guard; print(len(rr1_guard.foreign_running()))')" = 0 ]; do sleep 120; done; }
ev() { local m=$1 lab=$2 s=$3
  [ -f logs/phase5_done/${lab}_$s ] && return 0
  for try in 1 2 3 4; do guard; scripts/run_t1_eval.sh $m $lab $s thr > logs/phase5_${lab}_$s.try$try.log 2>&1
    [ $? = 0 ] && { mkdir -p logs/phase5_done; touch logs/phase5_done/${lab}_$s; return 0; }; sleep 60; done; return 1; }
L=p5blang; M=$O/model.jns
ev $M $L speed_30720_r2 || { log "B R1: no result"; exit 1; }
sp=$(grep -h "^result:" $(ls -td $HOME/.local/state/qwse/rr1-runs/*_t1_${L}_speed_30720_r2_qthr-* | head -1)/janas-bench-*.txt | tail -1)
dec=$(echo "$sp" | grep -oE "decode [0-9.]+" | cut -d' ' -f2); pre=$(echo "$sp" | grep -oE "prefill [0-9.]+" | cut -d' ' -f2)
log "B R1 speed: decode $dec prefill $pre (need 6.1 / 30.9, screen)"
awk -v d=$dec -v p=$pre 'BEGIN{exit !(d>=6.1 && p>=30.9)}' || { log "B fails R1"; log "phase5 B done"; exit 0; }
ev $M $L refusal_dev || exit 1
fr=$($PY -c "import json,glob; f=sorted(glob.glob('results/t1_${L}_refusal/refusal_*/summary.json'))[-1]; print(json.load(open(f))['rule_report']['false_refusals']['count'])")
log "B R2 false refusals $fr/20"; [ $fr -le 1 ] || { log "B fails R2"; log "phase5 B done"; exit 0; }
ev $M $L agent_dev24_s1 && ev $M $L agent_dev24_s2 || exit 1
ad=$($PY -c "import json; print(sum(json.load(open(f'results/t1_${L}_agent_dev24/seed{s}/summary.json'))['passed'] for s in (1,2)))")
log "B R3 agent-dev $ad/24"; [ $ad -ge 14 ] || { log "B fails R3"; log "phase5 B done"; exit 0; }
ev $M $L code_hard || exit 1
ch=$($PY -c "import json,glob; f=sorted(glob.glob('results/t1_${L}_code_hard/quality_*/summary.json'))[-1]; print(round(json.load(open(f))['aggregate']['overall_mean']*24))")
log "B R4 code-hard $ch/24"; [ $ch -ge 10 ] || { log "B fails R4"; log "phase5 B done"; exit 0; }
ev $M $L zh_dev || exit 1
zh=$($PY -c "import json,glob; f=sorted(glob.glob('results/t1_${L}_zh/quality_*/summary.json'))[-1]; print(sum(t['score'] for t in json.load(open(f))['tasks']))")
log "B R5 zh-dev $zh/5 (need >= 4)"; awk -v a=$zh 'BEGIN{exit !(a >= 4)}' || { log "B fails R5"; log "phase5 B done"; exit 0; }
ls results/lang_$L/*/summary.json >/dev/null 2>&1 || { scripts/wait_idle.sh
  QWSE_TOKENIZE_VOCAB=$ROOT/models/phase5/vocab/qwen3.6-35b-a3b-vocab.gguf $PY benchmarks/harness/bench_lang.py --model $M --tag lang_$L > logs/phase5_lang_$L.log 2>&1; }
lf=$($PY -c "import json,glob; f=sorted(glob.glob('results/lang_$L/*/summary.json'))[-1]; print(json.load(open(f))['language_fidelity'])")
log "B R6 language fidelity $lf"; awk -v a=$lf 'BEGIN{exit !(a >= 1.0)}' || { log "B fails R6"; log "phase5 B done"; exit 0; }
log "B passes R1-R6"
ev $M $L agent_v1_s1 && ev $M $L agent_v1_s2 || exit 1
ho=$($PY -c "import json; print(sum(json.load(open(f'results/t1_${L}_agent_v1/seed{s}/summary.json'))['passed'] for s in (1,2)))")
log "B held-out agent-v1 $ho/24 (need >= 18): $([ $ho -ge 18 ] && echo PASS || echo FAIL)"
log "phase5 B done"
