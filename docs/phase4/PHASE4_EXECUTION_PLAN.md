# Phase 4 — execution plan, conditional on the Phase 3 composite

## 0. Now (done on 2026-11-14, no model modified, queues untouched)

- Decisions recorded (PHASE4_DECISIONS.md, PROJECT_SPEC.md, claude.md).
- Tools in `phase4/qwse_p4/`. 28 tests pass, including real-tensor and real-runtime tests: `cd phase4 &&
  QWSE_REAL_TESTS=1 python -m unittest discover -s tests`.
  - inspector, matcher, graft, router (REAP stats, pruning simulation, HARC), context, langprune;
  - **new:** `stream` (BF16 streaming prune and merge), `gguf_prune` (lossless expert slicing on quantised GGUFs),
    `reap` (selection with protected corpora), `moe_capture` plus the C++ tool `llama-qwse-moe` (routing capture).
- Reference REAP checkpoints checked (PHASE4_REAP_PLAN.md §1).

## 1. Gate: the Phase 3 composite (due 15–16 Nov)

Frozen rule: composite ≥ 101 (+30 % over 77 = 100.1, integer scores), then the higher composite, then ≥ 7 tokens/s at 32k on this machine.

| outcome | action |
|---|---|
| Qwen3.6-35B-A3B ≥ 101 (alone, or above the 9B) | strategy C, §2 |
| only Qwen3.5-9B ≥ 101 | strategy A on the 9B, §3 |
| both < 101, or within noise of each other | §4: analysis first; the per-seed spread of each suite decides whether the difference is real; recommendation to the owner, no automatic choice |

## 2. Strategy C on Qwen3.6-35B-A3B

Each step needs the previous one to pass. **[auth]** marks heavy or irreversible steps that wait for the owner.

1. **Admission tests** of Huihui-Qwen3.6-35B-A3B-abliterated (local GGUF) and Huihui-Qwen-AgentWorld-35B-A3B-abliterated: thinking, refusals, licence files.
   Cost: hours of CPU/GPU; no download for Qwen3.6. AgentWorld's GGUF is about 21 GB **[auth]**.
2. **Calibration corpora** (PHASE4_REAP_PLAN §2). Cost: CPU minutes.
3. **Routing capture** on the full Q4_K_M, every corpus, all layers, plus FFN states on 3 layers.
   Cost: an overnight run alone; disk under 1 GB.
4. **REAP DEV curve**, 20–50 %, via `gguf_prune`. Cost: 13–17 GB of disk per variant at a time, about half a day
   of DEV runs per variant; total about 2–3 days of machine time.
5. **Choice of the pruning ratio** by the frozen rule.
6. **Merge experiments.**
   - BF16 sources needed: Qwen3.6 (abliterated) and AgentWorld (abliterated), about 141 GB **[auth]**. Storage:
     external SSD plus ThinkPad, or donor experts by Hub byte range.
   - Path A vs path B, λ grid, with `stream` and then GGUF conversion. The numpy qwen3_5_moe converter must be
     built first.
   - Cost: about 40–60 GB of output per variant, one at a time.
7. **Routing check after the merge**; HARC only if it fixes a measured DEV problem.
8. **Steering and SAE**, only with causal evidence. The Qwen-Scope SAEs for Qwen3.5-35B-A3B must reach an
   acceptable FVU on 3.6 first.
9. **Quantisation formats, Janas conversion, speed at 4k–64k.**
10. **One held-out validation:** composite, languages, refusals, thinking, speed at 32k.
11. **Name** (`qwen3.6-QWSE-E18-35b-a3b`), install in Ollama/Janas, push to the private repositories.

## 3. Strategy A on Qwen3.5-9B

1. **Admission tests.**
2. **Our own abliteration from BF16** (Qwen/Qwen3.5-9B, about 18 GB **[auth]**). Phase 1 direction method; streaming
   projection.
3. **Sibling fine-tunes of Qwen3.5-9B**: search, licence, uncensored/thinking checks; task-vector interpolation
   with a λ grid on DEV.
4. **Steering (E12-style) and Qwen-Scope SAEs for Qwen3.5-9B**, causal only.
5. **Quantisation, speculative decoding** (n-gram; the DFlash draft for Qwen3.5-9B exists, to verify), and the flash
   attention fix.
6. **One held-out validation, naming, install.**

## 4. Inconclusive results

- Compute the composite per seed and per suite.
- Report the difference between candidates against their seed-to-seed spread.
- Propose either a third seed of the deciding suites (DEV-free: coding-v1 thinking and agent-v1), or the choice
  with the better speed and memory profile.
- The owner decides.

## 5. Safety rules applied throughout

- Originals are never written.
- No E16 or Nemotron weights.
- Running queues are not interrupted.
- Space is measured by the dry run before each write.
- Temporary files stay until the final checkpoint is verified.
- Every output has a manifest with hashes.
- DEV is used for every choice; held-out once.
