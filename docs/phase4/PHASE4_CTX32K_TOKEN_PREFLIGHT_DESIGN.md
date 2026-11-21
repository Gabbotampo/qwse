# Phase 4 — ctx32k-dev-v2 token preflight design (2026-11-21)

**Status: designed and implemented as a separate component, synthetically tested. Equivalence with the frozen
runner NOT demonstrated.** The full ctx32k-dev-v2 suite stays blocked.

## 1. What the frozen token check does (`scripts/run_ctx32k_dev_v2.sh`, frozen, read only)

1. Self-check: `ctx32k_dev_v2.check(score_exec)`.
2. For every item:
   - `n` = the number of commas + 1 on the last stdout line of
     `tools/llama.cpp/build/bin/llama-tokenize -m <base Q4_K_M GGUF> -f <chatml(prompt)> --ids --log-disable --no-bos`;
   - `assert n + 2048 <= 32768`;
   - record `{tokens_with_template, chars, needle_position, seed}` in `results/<tag>/ctx32k_v2_tokens.json`.
3. Only then, `bench_quality.py --tasks benchmarks/tasks/ctx32k_dev_v2.py --ctx 32768 --n-predict 2048`.

**Dependencies:**
- the weights file: llama-tokenize reads the vocabulary from the GGUF;
- the repository's `tools/` build;
- `common.chatml`, i.e. the Qwen3 ChatML with an empty think block.

The task part (step 3) is already isolated as suite `ctx32k_tasks`.

## 2. Options examined

| option | finding |
|---|---|
| A. independent tokenizer of the identical revision | The official tokenizer used at freeze time was `tokenizer.json` of Qwen/Qwen3.6-35B-A3B, revision `345d467b`, 12 807 982 bytes, sha256 `5f9e4d49…` (PHASE4_T0C2_T0B §2). It was read in a throwaway environment outside the project. **It is not present locally**, and the `tokenizers` library is not installed. Obtaining either means a download or install, which is not authorised. Not available. |
| B. separate preflight | **Implemented**: `scripts/ctx32k_token_preflight.py`. `preflight(items, serialize, count)` reproduces the frozen logic exactly: per-item count of the serialised prompt, the frozen counting rule (`count_from_tokenize_stdout`, including its quirk that an empty list counts 1), `n + 2048 <= 32768` with the first failing item refusing the run, and the frozen record shape. Malformed input is refused, never estimated. |
| C. metadata-only tokenizer | Would read the GGUF header. Opening the weights file is not authorised in this phase. Not done. |
| B + frozen counts | `FrozenCounts` serves `results/ctx32k_v2_token_counts_official.json`, checked against its hash in `FROZEN_ctx32k-dev-v2.sha256` (`712c1a44…`). It requires `identical_string` true and `sent_tokens == official_template_tokens`. The three DEV items give 29 743, 29 816 and 29 607, identical to the rr1 run's GGUF counts. |

## 3. Why equivalence is not claimed

The frozen check re-tokenises at every run with the GGUF of the model under test. `FrozenCounts` is exact only if
both of the following hold:
- **the prompts are identical** to those frozen. The task file is frozen and its generation is seeded, but the
  generated items were not regenerated here. That would mean executing the task module, and this session only
  inspected code.
- **the tokenizer is the one the counts came from.** True for the base model by the earlier check (official =
  GGUF = Janas). **Not shown for any other GGUF**, e.g. future variants, even though the vocabulary is not meant to
  change.

The synthetic tests show the logic is the frozen one. They do not show that a counter other than the real GGUF
tokenizer gives the same numbers. That needs a future comparison with the real tokenizer, authorised separately.

## 4. Synthetic tests (`phase4/tests/test_ctx32k_preflight.py`, 11 tests, all passed)

**Fixtures:**
- an artificial byte-pair tokenizer: known merges; `<|im_start|>`, `<|im_end|>`, `<think>` and `</think>` as
  single special tokens; output printed like a `--ids` tool, with log lines and the id list last;
- a synthetic reference runner that replays the frozen block line by line.

| test | shown |
|---|---|
| random prompts (30 sets, mixed scripts) | preflight output identical to the reference runner's |
| special tokens | single tokens; the empty ChatML frame counts exactly its tokens |
| context limit | `n + budget == ctx` passes; one more refuses; the reference runner refuses at the same point |
| output budget | changing the budget moves the limit as expected |
| first item over the limit | refuses the whole run, naming that item |
| counting rule | commas + 1 on the last line; the empty-list quirk kept; empty output refused |
| malformed input | empty or non-list items, non-object items, non-text prompt, missing field, duplicate id, zero, negative, boolean, float or text counts, bad limits: all refused |
| ChatML fidelity | the reproduced serialisation equals the frozen `common.chatml` (imported read-only) |
| frozen counts (synthetic) | counts served; non-identical serialisation, inconsistent counts or an unknown id refused; a modified file is refused by its hash |
| frozen counts (real file) | hash-checked; 29 743 / 29 816 / 29 607, each within 32 768 − 2048 |

## 5. Decision

The full ctx32k-dev-v2 runner stays **blocked**. If the owner accepts frozen counts for the base model, a future
`ctx32k_full` suite could run the following, without weights:
1. the self-check in the sandbox;
2. this preflight with `FrozenCounts`;
3. the isolated task part.

For any other model, a real-tokenizer comparison would be needed first. Neither is enabled now.
