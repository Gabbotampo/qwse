#!/usr/bin/env bash
# Watch ggml-org/llama.cpp PR 33267 (Vulkan FA split_k rework). When its head changes, build the new head and its
# merge base with Vulkan, and measure both on this machine's Radeon Vega 7 (Renoir, 7 CUs) with the same test as our
# comment on the PR (Qwen3-8B fine-tune Q4_K_M, KV q8_0, -fa on, -ngl 99, tg128 at depth 0/4096/16384, 3 repetitions),
# plus test-backend-ops -o FLASH_ATTN_EXT on the head. Writes results/upstream/pr33267/<sha>/ and a draft reply;
# nothing is posted (the owner approves every public comment).
#   run by pr33267-watch.timer (hourly); state in results/upstream/pr33267/last_head
set -uo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
OUT=$ROOT/results/upstream/pr33267; mkdir -p "$OUT"
log() { echo "[$(date '+%F %T')] $*" >> "$OUT/watch.log"; }
read -r head state < <(gh api repos/ggml-org/llama.cpp/pulls/33267 --jq '.head.sha+" "+.state' 2>/dev/null) || exit 0
[ -n "${head:-}" ] || exit 0
last=$(cat "$OUT/last_head" 2>/dev/null || echo 3acfc24adfca2c9f878f0eab86c0897e7869bd3e)
[ "$head" = "$last" ] && exit 0
[ -f "$OUT/${head:0:9}/done" ] && { echo "$head" > "$OUT/last_head"; exit 0; }
log "new head ${head:0:9} (was ${last:0:9}), state $state"

# the machine must be free: no QWSE evaluation, no Inkling run, no model engine
while systemctl --user list-units 'qwse-*' --no-legend --state=active | grep -qvE "boost-watch|gttguard|pr33267"; do sleep 300; done
scripts/wait_idle.sh >/dev/null
read -r head state < <(gh api repos/ggml-org/llama.cpp/pulls/33267 --jq '.head.sha+" "+.state' 2>/dev/null) || exit 0

R=$ROOT/tools/llama.cpp-up
D=$OUT/${head:0:9}; mkdir -p "$D"
git -C "$R" fetch -q origin "pull/33267/head:pr33267-${head:0:9}" "master:refs/remotes/origin/master" || { log "fetch failed"; exit 1; }
base=$(git -C "$R" merge-base "$head" origin/master)
build() {  # sha dir; a build left from another version is never reused
  [ -x "$2/build/bin/llama-bench" ] && [ "$(git -C "$2" rev-parse HEAD 2>/dev/null)" = "$1" ] && return 0
  rm -rf "$2"; git -C "$R" worktree prune
  git -C "$R" worktree add -f --detach "$2" "$1" > "$D/worktree_$(basename $2).log" 2>&1 || return 1
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 nice -n 10 bash -c \
    "cmake -S '$2' -B '$2/build' -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF >'$D/cmake_$(basename $2).log' 2>&1 \
     && cmake --build '$2/build' -j4 --target llama-bench test-backend-ops >'$D/build_$(basename $2).log' 2>&1"
}
H=$ROOT/tools/pr33267-head; B=$ROOT/tools/pr33267-base
build "$head" "$H" || { log "head build failed (see $D)"; exit 1; }
build "$base" "$B" || { log "base build failed (see $D)"; exit 1; }
M=$(ls /home/ollama-models/blobs/sha256-ee58dc86* 2>/dev/null | head -1)     # qwen3-QWSE-E17-8b-uncensored, as in the comment
systemctl --user start qwse-gttguard 2>/dev/null || systemd-run --user --unit=qwse-gttguard --collect scripts/gtt_guard.sh >/dev/null 2>&1
for t in base head; do
  dir=$B; [ $t = head ] && dir=$H
  env -u LD_LIBRARY_PATH -u GGML_VK_FA_WG_PER_CORE "$dir/build/bin/llama-bench" -m "$M" -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 \
    -p 0 -n 128 -d 0,4096,16384 -o jsonl > "$D/$t.jsonl" 2> "$D/$t.err"
done
env -u LD_LIBRARY_PATH "$H/build/bin/test-backend-ops" -o FLASH_ATTN_EXT -b Vulkan0 > "$D/test_backend_ops.txt" 2>&1
tbo=$(grep -oE "[0-9]+/[0-9]+ tests passed" "$D/test_backend_ops.txt" | tail -1)

python3 - "$D" "$head" "$base" "$tbo" <<'PY'
import json, sys
from pathlib import Path
d, head, base, tbo = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
def rows(f):
    out = {}
    for line in (d / f).read_text().splitlines():
        try: r = json.loads(line)
        except ValueError: continue
        out[r.get("n_depth", 0)] = r.get("avg_ts")
    return out
b, h = rows("base.jsonl"), rows("head.jsonl")
lines = ["| depth | master (merge base) | this PR | change |", "|---:|---:|---:|---:|"]
for k in sorted(set(b) | set(h)):
    if b.get(k) and h.get(k):
        lines.append(f"| {k} | {b[k]:.2f} | {h[k]:.2f} | {100 * (h[k] / b[k] - 1):+.0f}% |")
table = "\n".join(lines)
(d / "summary.md").write_text(table + "\n")
draft = f"""Tested {head[:9]} on a Radeon Vega 7 (RADV RENOIR, 7 CUs), as before: tg128, Qwen3-8B fine-tune Q4_K_M, KV q8_0, -fa on, -ngl 99, 3 repetitions, against the merge base {base[:9]}:

{table}

test-backend-ops -o FLASH_ATTN_EXT: {tbo or "see attached run"}.

_Written with Claude_
"""
(d / "draft_reply.md").write_text(draft)
print(table)
PY
touch "$D/done"; echo "$head" > "$OUT/last_head"
# the builds are only needed for this measurement: free the 1.2 GB (the next version is built from scratch)
for w in "$H" "$B"; do git -C "$R" worktree remove --force "$w" 2>/dev/null || rm -rf "$w"; done; git -C "$R" worktree prune
log "measured ${head:0:9}: $(tr '\n' ' ' < "$D/summary.md")"
