#!/usr/bin/env bash
# 2026-11-14: user authorised removing checkpoints/e13/hf/nvidia__Nemotron-Cascade-8B ONLY (now: archived to the ThinkPad), after making E16 fully
# reproducible. Rebuild E16 with the current scripts; delete the donor only if the sha256 equals the kept E16.
# Waits for qwse-p3q5. Result appended to analysis/donors/E16_REPRODUCE.md.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p3q5; do sleep 120; done
DOC=analysis/donors/E16_REPRODUCE.md
WANT=931ca6faabaa89ddaad4d8eac17f03b91cc13d48a8a1d88aa9a52e5f2623b919
echo "== E16 rebuild $(date '+%T')"
python scripts/make_e13_donor.py --donor nvidia__Nemotron-Cascade-8B --lam 0.15 \
    --imatrix checkpoints/imatrix_e13/orig_mix.gguf --name e16_rebuild_check || { echo "rebuild failed"; exit 1; }
GOT=$(sha256sum models/experimental/e16_rebuild_check/model.gguf | cut -d' ' -f1)
echo "rebuild sha256 $GOT"
if [ "$GOT" = "$WANT" ]; then
  printf '\n- %s: rebuilt with the current scripts, sha256 %s, identical to E16. Donor moved to the ThinkPad archive.\n' "$(date '+%F %T')" "$GOT" >> $DOC
  rm -rf models/experimental/e16_rebuild_check
  # 2026-11-14 user plan: archive to the ThinkPad instead of deleting (verified copy, then local removal)
  # in its own unit, so that qwse-p3q7 (which waits for this one) is not held up by the slow network
  systemd-run --user --unit=qwse-archive-nemo --collect bash -c "cd $PWD && while systemctl --user is-active --quiet qwse-archive; do sleep 120; done; scripts/archive_to_thinkpad.sh checkpoints/e13/hf/nvidia__Nemotron-Cascade-8B"
  echo "identical: donor archived"
else
  printf '\n- %s: rebuild sha256 %s differs from E16 (%s). Donor KEPT; rebuild kept in models/experimental/e16_rebuild_check.\n' "$(date '+%F %T')" "$GOT" "$WANT" >> $DOC
  echo "DIFFERENT: donor kept"
fi
