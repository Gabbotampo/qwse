#!/usr/bin/env bash
# Phase 5 part D1 (docs/phase5/PHASE5_PLAN.md §3b): Qwen3.6's own MTP block, borrowed by E18 (Logics-SWE has none).
# Runs after part A: converts the block with hf2jns_mtp, then the R1 speed command on E18, on the base and on the
# part A finalist, each with the block beside the model (Janas picks up the block that fits from the model's folder,
# so the speed command is unchanged; 2-round screen, speed_30720_r2, owner's deadline). Output tokens are identical
# with and without drafts: speed only.
set -uo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
log() { echo "[$(date '+%F %T')] $*"; }
P5LOG=${P5LOG:?path of the part A log}
J=$HOME/janas/bin/x86_64-linux
PY="env -u LD_LIBRARY_PATH python3"
until grep -q "phase5 A done" $P5LOG && grep -q "phase5 B done" ${BLOG:?}; do sleep 300; done   # after part B (owner deadline: no overlap)
scope() { systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 nice -n 10 "$@"; }

D=$ROOT/models/phase5/mtp; mkdir -p $D
SRC=$QWSE_DATA/phase5/mtp/qwen3.6-35b-a3b-mtp-unfused.safetensors   # experts unfused (unfuse_mtp.py)
E18=$HOME/.local/share/janas/models/qwen3.6-QWSE-E18-35b-a3b.jns
MTP=$D/qwen3.6-35b-a3b-mtp-q4k.jns
if [ ! -f $MTP ]; then
  scope $J/hf2jns_mtp $E18 $SRC $MTP > $D/hf2jns_mtp.log 2>&1 && $J/jns_check $MTP --verify > $D/jns_check.log 2>&1 \
    || { log "D1: MTP conversion failed: $(tail -c 300 $D/hf2jns_mtp.log)"; rm -f $MTP; exit 1; }
  (cd $D && sha256sum $(basename $MTP) > $(basename $MTP).sha256 && sha256sum $SRC >> $(basename $MTP).sha256)
  log "D1: MTP block ok $(du -h $MTP | cut -f1) $(tail -1 $D/jns_check.log | cut -c1-80)"
fi

guard() { until [ "$($PY -c 'import sys; sys.path.insert(0,"scripts"); import rr1_guard; print(len(rr1_guard.foreign_running()))')" = 0 ]; do sleep 120; done; }
speed() {  # label model.jns -> R1 command with the block beside the model
  local lab=$1 m=$2 dir=$D/with_$1
  [ -f logs/phase5_done/${lab}_speed_30720_r2 ] && return 0
  mkdir -p $dir; ln -sfn $m $dir/model.jns; ln -sfn $MTP $dir/$(basename $MTP)
  for try in 1 2 3; do guard; QWSE_SPEED_EXTRA="--mtp $MTP" scripts/run_t1_eval.sh $dir/model.jns $lab speed_30720_r2 thr > logs/phase5_${lab}_speed.try$try.log 2>&1 \
    && { mkdir -p logs/phase5_done; touch logs/phase5_done/${lab}_speed_30720_r2; break; }; sleep 60; done
  local f; f=$(ls -td $HOME/.local/state/qwse/rr1-runs/*_t1_${lab}_speed_30720_r2_qthr-* | head -1)/janas-bench-*.txt
  log "D1: $lab $(grep -o 'drafts [^,]*' $f | head -1); $(grep -h '^result:' $f | tail -1)"
  grep -q "drafts from the conversation" $f && log "D1: $lab ran WITHOUT the MTP block (check the bench options)"
}

speed e18mtp $E18
# the base row (6.1 tok/s) was measured on the huihui JNS, now on the T7: a verified copy for this one run
B=$ROOT/models/phase5/base_restore/model.jns
if [ ! -f logs/phase5_done/basemtp_speed_30720_r2 ]; then
  mkdir -p $(dirname $B)
  rsync -rt --partial "thinkpad:$ARCHIVE/local/models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns" $B \
    || { log "D1: base restore failed"; exit 1; }
  want=$(grep -F "candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns" ARCHIVE_THINKPAD.tsv | tail -1 | cut -f4)
  got=$(echo "$(sha256sum $B | cut -d' ' -f1)  model.jns" | sha256sum | cut -c1-64)
  [ "$got" = "$want" ] || { log "D1: restored base differs from the archive index"; exit 1; }
  speed basemtp $B
fi
rm -f $B
chosen=$(grep -oE "(r025|r0125) passes R1-R6: chosen" $P5LOG | cut -d' ' -f1)
[ -n "$chosen" ] && speed ${chosen}mtp $ROOT/models/phase5/$chosen/model.jns
log "phase5 D1 done"
