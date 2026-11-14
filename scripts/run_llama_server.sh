#!/usr/bin/env bash
# Launch the llama-server binary bundled with Ollama directly on a GGUF file.
#
# Why: Ollama always serves the blob stored in /home/ollama-models. To benchmark
# the working copy or future experimental GGUFs with the *same* llama.cpp build
# (commit 39febd2ad, shipped in ollama 0.40.14) we run its llama-server binary
# ourselves, with the same flags Ollama uses (taken from `journalctl -u ollama`).
#
# Usage: scripts/run_llama_server.sh <model.gguf> [port] [n_gpu_layers] [ctx] [extra args...]
# Defaults mirror the Ollama runner of qwen3-8b-uncensored-32k:
#   -c 32768, -ngl auto (Ollama offloaded 32/37 layers), flash-attn on,
#   KV cache q8_0, batch 512, ubatch 512, 1 slot.
#
# Only one model fits in memory at a time: stop Ollama's model first
# (`ollama stop qwen3-8b-uncensored-32k`), the script refuses otherwise.
set -euo pipefail

MODEL="${1:?usage: $0 <model.gguf> [port] [ngl] [ctx] [extra...]}"
PORT="${2:-18080}"
NGL="${3:-auto}"
CTX="${4:-32768}"
shift $(( $# < 4 ? $# : 4 ))

unset LD_LIBRARY_PATH
OLLAMA_LIB=/usr/lib/ollama
# QWSE_LLAMA_BIN=local selects the project build (tools/llama.cpp, same commit 39febd2ad, Vulkan
# linked in); default is the binary shipped with Ollama.
if [ "${QWSE_LLAMA_BIN:-ollama}" = "local" ]; then
    SERVER_BIN="$(cd "$(dirname "$0")/.." && pwd)/tools/llama.cpp/build/bin/llama-server"
elif [ "${QWSE_LLAMA_BIN:-ollama}" = "p3" ]; then
    # Phase 3 runtime patches (tools/llama.cpp-p3, branch qwse-p3), e.g. GGML_VK_FA_WG_PER_CORE
    SERVER_BIN="$(cd "$(dirname "$0")/.." && pwd)/tools/llama.cpp-p3/build/bin/llama-server"
else
    SERVER_BIN="$OLLAMA_LIB/llama-server"
    export GGML_BACKEND_PATH="$OLLAMA_LIB/vulkan/libggml-vulkan.so"
fi

if ollama ps 2>/dev/null | tail -n +2 | grep -q .; then
    echo "error: Ollama has a model loaded, run 'ollama stop <model>' first" >&2
    exit 2
fi

exec "$SERVER_BIN" \
    --model "$MODEL" \
    --host 127.0.0.1 --port "$PORT" \
    --no-webui --offline \
    -c "$CTX" -np 1 \
    -ngl "$NGL" \
    --no-jinja --chat-template chatml \
    --cache-type-k q8_0 --cache-type-v q8_0 \
    --flash-attn on -b 512 -ub 512 \
    --metrics \
    "$@"
