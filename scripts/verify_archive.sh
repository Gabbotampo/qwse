#!/usr/bin/env bash
# Verify archived variants on QWSE_DATA against the sha256 in models/experimental/<v>/ARCHIVED.json.
# Reads are throttled (~60 MB/s, idle IO class): the USB enclosure hung once under sustained load (2026-11-10).
set -uo pipefail
cd "$(dirname "$0")/.."
for j in models/experimental/*/ARCHIVED.json; do
  v=$(basename "$(dirname "$j")")
  f=$(python3 -c "import json;print(json.load(open('$j'))['archived_to'])")
  want=$(python3 -c "import json;print(json.load(open('$j'))['sha256'])")
  got=$(ionice -c3 python3 - "$f" <<'PY'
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
  [ "$got" = "$want" ] && echo "$v OK" || echo "$v CORRUPT ($got)"
done
