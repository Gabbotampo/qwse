Tested 7bdd38b95 on a Radeon Vega 7 (RADV RENOIR, 7 CUs), as before: tg128, Qwen3-8B fine-tune Q4_K_M, KV q8_0, -fa on, -ngl 99, 3 repetitions, against the merge base 08cd108a1:

| depth | master (merge base) | this PR | change |
|---:|---:|---:|---:|
| 0 | 7.51 | 7.62 | +1% |
| 4096 | 5.76 | 5.75 | -0% |
| 16384 | 3.31 | 3.31 | -0% |

test-backend-ops -o FLASH_ATTN_EXT: 6044/6044 tests passed.

_Written with Claude_
