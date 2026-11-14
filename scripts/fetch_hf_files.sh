#!/usr/bin/env bash
# Download selected files of a HF repo at a pinned revision and verify each against the LFS sha256 of the Hub
# (small non-LFS files: size check only). Phase 3: draft models and SAE layers.
#   scripts/fetch_hf_files.sh <repo> <revision> <dest_dir> <file>...
set -uo pipefail
REPO=$1; REV=$2; DST=$3; shift 3
mkdir -p "$DST"
curl -sfL "https://huggingface.co/api/models/$REPO/revision/$REV?blobs=true" -o "$DST/api.json" || exit 1
for f in "$@"; do
  read -r sha size < <(python3 - "$DST/api.json" "$f" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
s = next(x for x in d["siblings"] if x["rfilename"] == sys.argv[2])
print((s.get("lfs") or {}).get("sha256", "-"), s.get("size", 0))
PY
)
  mkdir -p "$(dirname "$DST/$f")"
  curl -fL --retry 10 --retry-delay 5 -C - -s "https://huggingface.co/$REPO/resolve/$REV/$f" -o "$DST/$f" || { echo "$f download failed"; exit 1; }
  if [ "$sha" != "-" ]; then
    echo "$sha  $DST/$f" | sha256sum -c --quiet && echo "$f sha256 ok $sha" || { echo "$f SHA MISMATCH"; exit 1; }
    echo "$f $sha $size" >> "$DST/sha256.txt"
  else
    [ "$(stat -c %s "$DST/$f")" = "$size" ] && echo "$f size ok" || { echo "$f SIZE MISMATCH"; exit 1; }
  fi
done
echo "$REPO@$REV files complete"
