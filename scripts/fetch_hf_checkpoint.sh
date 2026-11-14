#!/usr/bin/env bash
# Download a HF safetensors checkpoint (pinned revision) to the QWSE_DATA SSD and verify every shard
# against the LFS sha256 published by the Hub.
#   scripts/fetch_hf_checkpoint.sh <repo> <revision>
set -uo pipefail
REPO=$1; REV=$2
DST=${QWSE_HF_DIR:-$QWSE_DATA/QWSE/hf}/${REPO//\//__}
mkdir -p "$DST"
curl -sfL "https://huggingface.co/api/models/$REPO/revision/$REV?blobs=true" -o "$DST/api.json" || exit 1
for f in config.json generation_config.json tokenizer_config.json model.safetensors.index.json README.md LICENSE; do
  curl -sfL "https://huggingface.co/$REPO/resolve/$REV/$f" -o "$DST/$f" || true
done
python3 - "$DST/api.json" > "$DST/shards.txt" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
for s in d["siblings"]:
    if s["rfilename"].endswith(".safetensors"):
        print(s["rfilename"], s["lfs"]["sha256"], s["size"])
PY
while read -r f sha size; do
  if [ -f "$DST/$f" ] && [ "$(stat -c %s "$DST/$f")" = "$size" ] && echo "$sha  $DST/$f" | sha256sum -c --quiet 2>/dev/null; then
    echo "$f already ok"; continue
  fi
  curl -fL --retry 10 --retry-delay 5 -C - -s "https://huggingface.co/$REPO/resolve/$REV/$f" -o "$DST/$f" || { echo "$f download failed"; exit 1; }
  echo "$sha  $DST/$f" | sha256sum -c --quiet && echo "$f ok" || { echo "$f SHA MISMATCH"; exit 1; }
done < "$DST/shards.txt"
echo "$REPO@$REV complete"
