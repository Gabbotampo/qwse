# Flash-attention split fix re-measured on llama.cpp b12845 (2026-11-30)

Patch 0006 ported by hand to b12845 (`tools/patches-b12845/`), plus an uncommitted `GGML_VK_FA_CEIL` test switch.
Model: qwen3-QWSE-E17-8b-uncensored (Ollama blob ee58dc86), Vulkan RADV Renoir, KV q8_0, -fa on, -ngl 99, tg128, -r 3.

| target WGs per CU | d0 | d4096 | d16384 | file |
|---|---:|---:|---:|---|
| 2 (upstream) | 7.65 | 5.78 | 3.33 | wg2.jsonl |
| 2, CEIL_DIV | 7.64 | 6.39 | 4.31 | ceil_wg2_16k.jsonl |
| 4 | 7.65 | 6.62 | 4.73 | wg4_16k.jsonl |
| 8 | 7.63 | 6.73 | 4.97 | wg8_16k.jsonl |
| 16 | 7.65 | 6.76 | 4.94 | wg16.jsonl |

Depths 24576 and 32000 exhaust the 7.6 GiB GTT with this build; those runs were stopped by scripts/gtt_guard.sh
(`killed_32k/`). test-backend-ops -o FLASH_ATTN_EXT with target 8: 5860/5860 passed.
Upstream comment posted 2026-11-30 (owner approved): https://github.com/ggml-org/llama.cpp/pull/33267#issuecomment-7269976938
