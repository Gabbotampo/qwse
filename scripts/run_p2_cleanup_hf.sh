#!/usr/bin/env bash
# After the E15 builds: verify the HF checkpoint copies on QWSE_DATA (throttled sha256 against the Hub LFS hashes),
# then delete the internal copies (checkpoints/e13/hf). Also archive e6_prune5_reason once E14 is done.
set -uo pipefail
cd "$(dirname "$0")/.."
until [ -f models/experimental/e15b_bf16_prune_e12/MANIFEST.json ] || journalctl --user -u qwse-p2e15 --no-pager | grep -q "E15b build failed"; do
  systemctl --user is-active --quiet qwse-p2e15 || break; sleep 120; done
SSDHF=$QWSE_DATA/QWSE/hf
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted, nothing deleted"; exit 1; }
for repo in Qwen__Qwen3-8B Lego-X__SWE-Lego-Qwen3-8B; do
  ok=1
  while read -r f sha size; do
    got=$(ionice -c3 python3 - "$SSDHF/$repo/$f" <<'PY'
import hashlib, sys, time
h = hashlib.sha256(); t0 = time.time(); n = 0
with open(sys.argv[1], "rb") as fh:
    while True:
        b = fh.read(8 << 20)
        if not b: break
        h.update(b); n += len(b)
        lag = n / 60e6 - (time.time() - t0)
        if lag > 0: time.sleep(lag)
print(h.hexdigest())
PY
)
    [ "$got" = "$sha" ] && echo "$repo/$f SSD copy OK" || { echo "$repo/$f SSD copy BAD"; ok=0; }
  done < "$SSDHF/$repo/shards.txt"
  if [ $ok = 1 ]; then rm -f checkpoints/e13/hf/$repo/*.safetensors; echo "$repo internal copy deleted (SSD copy verified)"; fi
done
while systemctl --user is-active --quiet qwse-p2e14; do sleep 120; done
scripts/archive_variants.sh e6_prune5_reason
df -h /home | tail -1
