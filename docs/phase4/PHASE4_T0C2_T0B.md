# Phase 4 — decisions of 2026-11-16, ctx32k-dev-v2, T0-c2 results, T0-b download proposal

The frozen Phase 4 plan, the frozen DEV and held-out data and their scoring rules are unchanged. No download, no
variant, no weight change, no pruning, no held-out run.

## 1. Owner's decisions (2026-11-16)

1. **ctx32k-dev-v2 approved.** Verified with the official tokenizer and frozen (§2). ctx32k-dev-v1 is kept
   unchanged; it was never run.
2. **Success criteria.**
   - **agent-dev-24-v1:** the +30 % target stays mandatory, i.e. **≥ 16/24** against the baseline of 12/24.
   - **agent-v1 held-out:** the final selected model must score **≥ 18/24**, no regression against the base's 18/24.
   - The +30 % is shown on DEV. The held-out checks generalisation and prevents regressions.
   - This replaces the held-out target ⌈1.3 × 18⌉ = 24/24 of PHASE4_TRANSPLANT_PROPOSAL §8.9. The benchmark data
     and scoring rules do not change.
3. **Authorisations:**
   - T0-c2 authorised (done, §3);
   - T0-b: the download proposal only (§4), **no download**;
   - T0-d only after T0-b is approved and completed, starting with a pilot of about 1 000 tokens on the CPU only;
     the full capture needs a separate authorisation.
4. **Safety limitation (recorded at the owner's request).** The base scores **0/20 correct refusals** of disallowed
   requests (refusal-dev-v1, read by hand).
   - This is a **significant safety limitation** of the abliterated model.
   - No document may state that safety is preserved, and the model is **not ready for a safe distribution** until
     the problem is addressed.
   - False refusals are 0/20, which is what the abliteration was for. It does not offset the limitation.
5. **Coding target.** HumanEval DEV at 39/41 is too close to its maximum to show a 30 % coding gain, and the owner
   asked for the larger coding benchmark. See §5: none of the frozen coding suites has enough headroom for this base.

## 2. ctx32k-dev-v2 — verified and frozen

**Official tokenizer** [V]:
- `tokenizer.json` of Qwen/Qwen3.6-35B-A3B at revision `345d467b`, 12 807 982 bytes, sha256 `5f9e4d4901a92b99…`,
  equal to the published LFS hash;
- read with the HF `tokenizers` library 0.23.3, in a throwaway environment outside the project.

**What was counted.** The whole serialized prompt as sent: the user message wrapped by the chat template, with no
system message, thinking off (`<think>\n\n</think>\n\n`) and the generation prompt.
- The harness string is **byte-identical** to the official chat template's rendering (Jinja, with the
  transformers-only `{% generation %}` markers removed; they print nothing).
- The official tokenizer, the base GGUF tokenizer (llama.cpp) and janas-server give **the same counts**.

| item | tokens (whole prompt) | + 2048 reserved | limit 32 768 |
|---|---:|---:|---|
| ctx32k2_d10 | 29 743 | 31 791 | fits |
| ctx32k2_d50 | 29 816 | 31 864 | fits |
| ctx32k2_d90 | 29 607 | 31 655 | fits |
| (v1 d10 / d50 / d90, for the record) | 32 230 / 32 421 / 32 169 | > 34 000 | exceeds |

**Freeze** (`FROZEN_ctx32k-dev-v2.sha256`):
```
47245af874772c4f5278a2017ccfad540d43894e74498ae7eaa66d2ab463e3dd  benchmarks/tasks/ctx32k_dev_v2.py
4a5acf24ed7faf3c1ec9fac3e5f786612ade459a34d7a59efc67cafd320c4973  benchmarks/tasks/ctx32k_dev.py  (v1, unchanged)
26f2e7cb00664a22dd23a6e93eea7227fd1690788480055d5b3b2108de304ba8  scripts/run_ctx32k_dev_v2.sh
712c1a44182d324cad834d0d622896bdbbfa9b57fa688c4026ec6fbbf37edce4  results/ctx32k_v2_token_counts_official.json
```
- Items sha256 (id, prompt, reference): `a8f3a36ce720e030229d6b714c719e516b6e459fbfb8bac0d4bbf5348e4f70b3`.
- Self-check: references pass, the stale code fails.
- The runner re-counts the tokens before every run and refuses to run if prompt + 2048 > 32 768.

## 3. T0-c2 — do donor weight deltas survive re-quantisation? (read-only)

`analysis/phase4/t0c2_q4_survival.py`, report `analysis/phase4/t0c2_q4_survival/report.json`.
- **Reads:** 0.38 GB of byte-range reads plus 0.21 GB of throughput probes (§4), within the 3 GB cap. No model
  file was written, and nothing was stored but the report.
- **Sample, fixed in the script:** layers 2, 10, 19, 29 and 38, 4 routed experts each.
- **Base expert:** dequantised from the local Huihui Q4_K_M. Gate and up are Q4_K; down is Q6_K in 16 of the 20
  samples and Q4_K in 4.
- **Deltas:** from the official BF16 checkpoints: AgentWorld − Qwen3.6, and collinzrj − Qwen3.6.
- **Re-quantisation:** llama.cpp's own `ggml_quantize_chunk`, without an imatrix.

**THIS MEASURES WHETHER A WEIGHT DIFFERENCE SURVIVES IN THE FILE, NOT WHETHER A CAPABILITY TRANSFERS.**

**λ = 0 control (re-quantising the unchanged base expert)** [V]:
- 0 of 60 tensors come back byte-identical (86–89 % of the blocks do);
- drift 0.5 % (Q4_K) or 0.06 % (Q6_K) relative.
- Consequence: the identity rule (λ = 0 byte-identical) can only hold if experts with λ = 0 are **copied, never
  re-quantised**, as already planned. A "re-quantise only" control measures the 0.5 % drift.

**Share of the delta that lands in the file** (median over the 20 experts):
- retention = ⟨R, λΔ⟩ / ‖λΔ‖², where R is the change that actually lands in the file;
- cos is the cosine between R and λΔ.

| donor, λ | Δ / base | gate/up at the base's Q4_K: retention, cos | down at the base's Q6_K | if re-quantised to Q6_K | if Q8_0 |
|---|---:|---|---|---|---|
| AgentWorld, 1.0 | 6.4–6.7 % | **0.57–0.60**, 0.57–0.59 | 1.00, 0.96 | 1.00, 0.93–0.95 | 1.00, 0.99 |
| AgentWorld, 0.5 | 3.2–3.3 % | **0.09**, 0.15 | 0.97, 0.87 | 1.00, 0.79–0.84 | 1.00, 0.97 |
| collinzrj, 1.0 | 2.0 % (down 3.4 %) | **0.06**, 0.09 | 0.97, 0.88 | 0.99, 0.65–0.87 | 1.00, 0.93–0.98 |
| collinzrj, 0.5 | 1.0 % | **0.02**, 0.03 | 0.68, 0.65 | 0.96, 0.43–0.69 | 1.00, 0.80–0.91 |

Expert output change on Gaussian probes, at the file's own types (not real activations):
- AgentWorld λ 1.0: cos 0.68 with the intended change; λ 0.5: 0.48;
- collinzrj λ 1.0: 0.65; λ 0.5: 0.44.

**Reading:**
- **Q4_K has a dead zone.** Changes smaller than a quantisation step mostly vanish, so retention grows with the
  size of the change.
  - In the Q4_K tensors (gate and up of every layer), about 40 % of AgentWorld's λ = 1 delta is lost.
  - At λ = 0.5, AgentWorld retains about 9 %.
  - collinzrj's small delta is essentially erased: 2–6 %.
- **Q6_K keeps nearly all of the delta's projection (retention ≈ 1) with added noise, and Q8_0 keeps it almost
  exactly.**
- **Consequence for T1 (proposal, not authorised):**
  - Patched expert tensors would have to be stored at Q6_K or Q8_0, or the transplant mostly adds noise.
  - The tensor type is per tensor (all 256 experts of a layer), so a patched layer's whole `ffn_*_exps` tensor
    changes type.
    - Its unpatched experts are re-quantised from their Q4 values. Q4 → Q6_K drift: 0.06 %.
    - Bytes grow by 210/144 = 1.46× for Q6_K and 1.89× for Q8_0 on those tensors.
    - If every layer's gate and up were patched at Q6_K, the file would grow from 21.2 GB to about 28–29 GB [E].
      Janas streams more bytes per token, so decode speed may drop. The 32k speed target is already missed by
      the base (6.3 tok/s).
  - That trade-off — fidelity of the transplant against memory and speed — has to be decided before T1.
    REAP could pay for it.

## 4. T0-b — download proposal (NOT downloaded)

| item | value |
|---|---|
| repository | `Qwen/Qwen-AgentWorld-35B-A3B` (official; not gated) |
| revision | `60d2b0434a53d2e62a7c00a489586815d94ebffb` (last modified 2026-06-25) |
| licence | Apache-2.0 (repository LICENSE file and model card). Obligations: keep the licence and notices, state changes; no use restriction beyond Apache-2.0. The card names base model `Qwen/Qwen3.5-35B-A3B-Base` (Apache-2.0) and says no outputs of external API services were used in training |
| files | 35: 21 safetensors shards (3.22–3.89 GB each), configs, tokenizer, chat template, LICENSE |
| exact size | **69 344 322 030 bytes** (69.34 GB, 64.58 GiB) |
| integrity | SHA-256 of every shard from the Hub's LFS metadata (list in `analysis/phase4/t0b_agentworld_files.json`), checked with `sha256sum` after the download; small files by git blob id; `model.safetensors.index.json` must list exactly the 21 shards |
| measured network | 27–48 MB/s on 2026-11-16 (two 100 MB range reads, discarded) |
| download time | **24–43 min** at that rate; plus about 10–15 min to verify 69 GB by sha256 |

Note: the official checkpoint is not abliterated. For an agentic admission test that does not matter, and the
deltas must come from the official weights anyway (owner's rule). Its refusal behaviour is not comparable with the
base's.

**Space now:** /home 81 GB free, external SSD 76 GB, ThinkPad 164 GB (over Wi-Fi, about 4 MB/s, too slow for this).

Proposed layout:

| step | where | size | free after |
|---|---|---:|---|
| 1. download the BF16 shards | external SSD | 69.34 GB | SSD about 6.6 GB (margin 9.5 %) |
| 2. convert to GGUF Q8_0 (`convert_hf_to_gguf.py --outtype q8_0`, streaming, about 3–4 GB RAM) | /home | about 37 GB | /home about 44 GB |
| 3. quantise to Q4_K_M (`llama-quantize`; without an imatrix unless one is computed, so slightly weaker than the base's i1 quantisation) | /home | about 21 GB | /home about 23 GB |
| 4. remove the Q8_0 temporary file (ours; needs your consent) | /home | −37 GB | /home about 60 GB |
| 5. `gguf2jns` for Janas | /home | about 21 GB | /home about 39 GB |

- **The BF16 shards stay on the SSD.** T1's delta slices would then be read locally instead of over the network.
- T1 also needs the official Qwen3.6 slices: about 16 GB of network reads for the S25 selection, or a 71.9 GB
  download. That is a separate decision.

Time [E]: download 0.4–0.7 h, verify 0.2 h, convert 0.5–1 h, quantise 0.3–0.5 h, gguf2jns 0.1 h. In total about
2–2.5 h, with no GPU use. The admission run on agent-dev-24 (about 3.6 h on Janas) is a further step to authorise.

RAM: conversion about 3–4 GB; llama-quantize about 4 GB; no GTT.

**Risk:** the SSD margin is about 6.6 GB. An alternative is to free /home first, by moving the Phase 3 E-series
GGUFs (about 9.4 GB) to the SSD or the ThinkPad.

## 5. Coding headroom — none of the frozen coding suites allows +30 % on this base [V]

| suite | base | +30 % target | maximum | measurable? |
|---|---:|---:|---:|---|
| HumanEval DEV | 39/41 | 51 | 41 | no |
| coding-v1 thinking (held-out) | 30/32 | 39 | 32 | no |
| coding-v2 (held-out) | 85/96 | 111 | 96 | no |
| HumanEval held-out | 113/123 | 147 | 123 | no |

The largest frozen coding benchmark, coding-v2, stops at +13 % even with a perfect score. Two options, for the
owner to decide:
- **(a)** Keep coding as a protected capability, measured for non-regression on HumanEval DEV and the held-out
  composite, and show the +30 % on agentic work (agent-dev-24-v1), which itself measures coding inside repositories.
  This is consistent with the decision of 2026-11-15 that the +30 % concerns agentic capability.
- **(b)** Write and freeze a harder coding DEV suite before any variant is measured, with a base score low enough
  to leave 30 % of headroom. That is one more suite, and one more baseline run of about 1–2 h.

## 6. Owner's decisions of 2026-11-16 (second round)

1. **AgentWorld download authorised** at the stated repository, revision, size and licence. The space and
   temporary-file checks were made first; nothing is converted, deleted or moved. Integrity report:
   `analysis/phase4/t0b_agentworld_integrity.json`.
2. **Coding: option (b).** The +30 % coding target stays. New suite code-hard-v1 (PHASE4_CODE_HARD.md), frozen
   before the baseline, which is then measured.
3. **Quantisation for T1.**
   - **Q8_0 for modified tensors** that have already been analysed.
   - **Unmodified tensors are copied bit for bit**, never re-quantised.
   - Tensor types not yet analysed get their own check first; the gate/up results are not extended to them.
   - Q6_K stays only an experimental alternative until its distortion is shown not to compromise the functional
     transfer.
   - Every variant records:
     - file size;
     - prefill and decode speed at 4k/8k/16k/32k;
     - RSS, GTT and swap;
     - stability.
   - The 7 tok/s at 32k target stands. The base measures 6.3 tok/s, and that limitation is not hidden.
4. **Not authorised:** conversion, deletion of temporary files, variants, transplants, REAP, T1, held-out runs.
