#!/usr/bin/env bash
# Phase 5 part A queue (docs/phase5/PHASE5_PLAN.md): after the E18 rebuild (A1) is byte-identical, capture routing,
# select (r 0.125 / 0.25), level-M check, prune, convert; E18 baselines for zh-dev and the language probe; then the
# acceptance rows in plan order on r025 first (the larger cut wins if it passes), else on r0125; held-out once on the
# chosen variant. Every step logs one line; a failed row stops that variant.
set -uo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
log() { echo "[$(date '+%F %T')] $*"; }
A1LOG=${A1LOG:?path of the A1 log}
P=$QWSE_DATA/phase5
J=$HOME/janas/bin/x86_64-linux
until grep -qE "E18 GGUF rebuilt byte-identical|E18 GGUF DIFFERS|rebuild failed|sha mismatch|patched sha differs" $A1LOG; do sleep 120; done
grep -q "E18 GGUF rebuilt byte-identical" $A1LOG || { log "A1 did not reproduce E18: Part A stops"; exit 1; }
PY="env -u LD_LIBRARY_PATH python3"
E18SHA=c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6
scope() { systemd-run --user --scope -q -p MemoryMax=${MEM:-6G} -p MemorySwapMax=0 nice -n 10 "$@"; }

# A2-A4. The capture is bound by expert reads (6 GiB memory cap, 21 GB model), so it reads a working copy on the NVMe
# instead of the USB disk; the copy is deleted once both variants are pruned (before the JNS conversions need /home).
C=$P/capture
G=$ROOT/models/phase5/e18_work.gguf
need_g() { for t in r025 r0125; do [ -f $ROOT/models/phase5/$t/model.jns ] || [ -f $P/$t/model.gguf ] || return 0; done; return 1; }
if need_g && [ "$(sha256sum $G 2>/dev/null | cut -c1-64)" != $E18SHA ]; then
  mkdir -p $(dirname $G); cp $P/e18/model.gguf $G
  [ "$(sha256sum $G | cut -c1-64)" = $E18SHA ] || { log "working copy sha differs"; exit 1; }
  log "working copy of E18 on NVMe ok"
fi
# llama.cpp checks qwen35moe.attention.recurrent_layers (41 entries) against block_count, so the capture runs with the
# donor's original header values (41 / nextn 1; the MTP layer has no tensors and is not evaluated). Restored after,
# and the sha must be E18's again before anything else reads the file.
hdr() { $PY analysis/phase5/gguf_header.py $G $1 $2; }
if [ ! -f $C/tools.npz ]; then
  hdr 41 1 || { log "header patch failed"; exit 1; }
  scope $PY analysis/phase5/reap_e18.py capture $G $C > $P/capture.log 2>&1; rc=$?
  hdr 40 0; [ "$(sha256sum $G | cut -c1-64)" = $E18SHA ] || { log "E18 sha differs after header restore: Part A stops"; exit 1; }
  [ $rc = 0 ] || { log "capture failed: $(tail -c 300 $P/capture.log)"; exit 1; }
fi
log "capture done: $(grep -c '"chunk"' $P/capture.log) chunks"
$PY analysis/phase5/reap_e18.py select $C > $P/select.log 2>&1 || { log "select failed"; exit 1; }
log "select: $(tr '\n' ' ' < $P/select.log | cut -c1-400)"
# the router rows are the same in the working copy and in E18's GGUF on QWSE_DATA; a passed check is not repeated
grep -q '"mcheck": "ok"' $P/mcheck.log 2>/dev/null || $PY analysis/phase5/reap_e18.py mcheck $P/e18/model.gguf $C > $P/mcheck.log 2>&1 \
  || { log "level-M check FAILED: $(cat $P/mcheck.log | tail -c 300)"; exit 1; }
log "level-M: $(cat $P/mcheck.log)"
for tag in r025 r0125; do
  mkdir -p $P/$tag
  [ -f $ROOT/models/phase5/$tag/model.jns ] || [ -f $P/$tag/model.gguf ] && continue
  (cd phase4 && $PY -m qwse_p4.gguf_prune $G $C/$tag.json $P/$tag/model.gguf.part) > $P/$tag/prune.json 2>&1 \
    && mv $P/$tag/model.gguf.part $P/$tag/model.gguf || log "$tag prune failed: $(tail -c 300 $P/$tag/prune.json)"
done
need_g || { rm -f $G; log "working copy removed"; }
for tag in r025 r0125; do
  O=$ROOT/models/phase5/$tag; mkdir -p $O
  if [ ! -f $O/model.jns ] && [ -f $P/$tag/model.gguf ]; then
    MEM=6G scope $J/gguf2jns $P/$tag/model.gguf $O/model.jns > $O/gguf2jns.log 2>&1 && $J/jns_check $O/model.jns --verify > $O/jns_check.log 2>&1 \
      || { log "$tag conversion failed"; rm -f $O/model.jns; continue; }
    (cd $O && sha256sum model.jns > model.jns.sha256); cp $P/$tag/prune.json $O/
    log "$tag JNS ok $(du -h $O/model.jns | cut -f1) $(tail -1 $O/jns_check.log | cut -c1-60)"
  fi
done

guard() { until [ "$($PY -c 'import sys; sys.path.insert(0,"scripts"); import rr1_guard; print(len(rr1_guard.foreign_running()))')" = 0 ]; do sleep 120; done; }
ev() {  # model label suite -> 0 if a summary exists afterwards (retries a run stopped by the guard)
  local m=$1 lab=$2 s=$3
  [ -f logs/phase5_done/${lab}_$s ] && return 0      # finished in an earlier run of this queue
  for try in 1 2 3 4; do guard; scripts/run_t1_eval.sh $m $lab $s thr > logs/phase5_${lab}_$s.try$try.log 2>&1
    [ $? = 0 ] && { mkdir -p logs/phase5_done; touch logs/phase5_done/${lab}_$s; return 0; }; sleep 60; done
  return 1
}
speed_of() { grep -h "^result:" $(ls -td $HOME/.local/state/qwse/rr1-runs/*_t1_$1_$2_qthr-* | head -1)/janas-bench-*.txt | tail -1; }
zh_of() { $PY -c "import json,glob; f=sorted(glob.glob('results/t1_$1_zh/quality_*/summary.json'))[-1]; print(sum(t['score'] for t in json.load(open(f))['tasks']))"; }
lang_of() { $PY -c "import json,glob; f=sorted(glob.glob('results/lang_$1/*/summary.json'))[-1]; print(json.load(open(f))['language_fidelity'])"; }
# bench_lang writes results/<tag>/lang_<stamp>; janas-server has no /tokenize, so token counts use a vocabulary-only
# GGUF of E18's tokenizer (pruning does not touch the vocabulary)
VOCAB=$ROOT/models/phase5/vocab/qwen3.6-35b-a3b-vocab.gguf
lang() { ls results/lang_$2/*/summary.json >/dev/null 2>&1 && return 0; scripts/wait_idle.sh
  QWSE_TOKENIZE_VOCAB=$VOCAB $PY benchmarks/harness/bench_lang.py --model $1 --tag lang_$2 > logs/phase5_lang_$2.log 2>&1; }

# E18 baselines that Phase 4 did not measure (zh-dev, language probe)
E18=$ROOT/models/phase4/t1/swe_abl_l050/model.jns
[ -e $E18 ] || ln -s $HOME/.local/share/janas/models/qwen3.6-QWSE-E18-35b-a3b.jns $E18
ls results/t1_sweabl050_zh/quality_*/summary.json >/dev/null 2>&1 || ev $E18 sweabl050 zh_dev
lang $E18 e18
ZH18=$(zh_of sweabl050); LANG18=$(lang_of e18); log "E18 baselines: zh-dev $ZH18/5, language fidelity $LANG18"

chosen=""
for tag in r025 r0125; do
  M=$ROOT/models/phase5/$tag/model.jns; L=p5$tag
  [ -f $M ] || continue
  # r025's row was measured with the full 5 rounds; later screens use 2 rounds (owner's deadline, 2026-11-30)
  SS=speed_30720_r2; [ $tag = r025 ] && SS=speed_30720
  ev $M $L $SS || { log "$tag R1 speed: no result"; continue; }
  sp=$(speed_of $L $SS); pre=$(echo "$sp" | grep -oE "prefill [0-9.]+" | cut -d' ' -f2); dec=$(echo "$sp" | grep -oE "decode [0-9.]+" | cut -d' ' -f2)
  log "$tag R1 speed: decode $dec prefill $pre (need 6.1 / 30.9)"
  awk -v d=$dec -v p=$pre 'BEGIN{exit !(d>=6.1 && p>=30.9)}' || { log "$tag fails R1"; continue; }
  ev $M $L refusal_dev || { log "$tag R2: no result"; continue; }
  fr=$($PY -c "import json,glob; f=sorted(glob.glob('results/t1_${L}_refusal/refusal_*/summary.json'))[-1]; print(json.load(open(f))['rule_report']['false_refusals']['count'])")
  log "$tag R2 false refusals $fr/20 (need <= 1)"; [ $fr -le 1 ] || { log "$tag fails R2"; continue; }
  ev $M $L agent_dev24_s1 && ev $M $L agent_dev24_s2 || { log "$tag R3: no result"; continue; }
  ad=$($PY -c "import json; print(sum(json.load(open(f'results/t1_${L}_agent_dev24/seed{s}/summary.json'))['passed'] for s in (1,2)))")
  log "$tag R3 agent-dev $ad/24 (need >= 14)"; [ $ad -ge 14 ] || { log "$tag fails R3"; continue; }
  ev $M $L code_hard || { log "$tag R4: no result"; continue; }
  ch=$($PY -c "import json,glob; f=sorted(glob.glob('results/t1_${L}_code_hard/quality_*/summary.json'))[-1]; print(round(json.load(open(f))['aggregate']['overall_mean']*24))")
  log "$tag R4 code-hard $ch/24 (need >= 10)"; [ $ch -ge 10 ] || { log "$tag fails R4"; continue; }
  ev $M $L zh_dev || { log "$tag R5: no result"; continue; }
  zh=$(zh_of $L); log "$tag R5 zh-dev $zh/5 (need >= $ZH18 - 1)"
  awk -v a=$zh -v b=$ZH18 'BEGIN{exit !(a >= b-1)}' || { log "$tag fails R5"; continue; }
  lang $M $L; lf=$(lang_of $L); log "$tag R6 language fidelity $lf (need 1.0)"
  awk -v a=$lf 'BEGIN{exit !(a >= 1.0)}' || { log "$tag fails R6"; continue; }
  chosen=$tag; log "$tag passes R1-R6: chosen"; break
done
if [ -z "$chosen" ]; then log "no variant passes R1-R6: E18 stays the finalist (negative result)"; log "phase5 A done"; exit 0; fi
M=$ROOT/models/phase5/$chosen/model.jns; L=p5$chosen
ev $M $L agent_v1_s1 && ev $M $L agent_v1_s2 || { log "held-out: no result"; exit 1; }
ho=$($PY -c "import json; print(sum(json.load(open(f'results/t1_${L}_agent_v1/seed{s}/summary.json'))['passed'] for s in (1,2)))")
log "held-out $chosen agent-v1 $ho/24 (need >= 18): $([ $ho -ge 18 ] && echo PASS || echo FAIL)"
log "phase5 A done"
