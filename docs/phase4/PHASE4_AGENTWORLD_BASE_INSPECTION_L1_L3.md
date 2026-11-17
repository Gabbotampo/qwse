# Phase 4 — Qwen3.5-35B-A3B-Base inspection, L1–L3 (2026-11-17)

- **Authorised:** L1, L2 and L3 only, read only, partial reads only. The provisional working choice is F-B: the
  existing formula read as an interpolation towards AgentWorld.
- **Starting point:** PHASE4_AGENTWORLD_LINEAGE_AUDIT.md (commit `972b163`).
- **Not done:** L4, L5, C8, T1-a, any change of formula or λ, any repeat of V2; no conversion, variant, weight
  change, inference, move, deletion or overwrite.
- The frozen T1 specification (`FROZEN_t1-spec-v1.sha256`), the frozen Phase 4 plan and earlier reports are
  unchanged.

Evidence labels:
- **[V]** verified (data read, hash or metadata);
- **[I]** interpretation;
- **[H]** hypothesis.

Weight-level comparisons are not evidence of functional transfer.

---

## 1. Checkpoint examined and identity of the data [V]

- **Base:** `Qwen/Qwen3.5-35B-A3B-Base`, revision `0f0813072d2358973511097385626f21fcb6d422`. Every revision of this
  repository carries the same 14 weight files (audit §2).
- **Identity of every byte read:**
  - For each of the 14 shards, a HEAD request without redirect, at the pinned revision and with no body, returned
    `X-Linked-Etag` (the LFS sha256) and `X-Linked-Size`.
  - **14/14 equal the LFS oid and size of the revision's file tree.** The ranges read therefore come from exactly
    those objects.
- **Comparison models:**
  - `Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7`, by HTTP Range;
  - `Qwen/Qwen-AgentWorld-35B-A3B@60d2b043`, local copy, 35/35 files verified.

## 2. Access method and transfers [V]

- **Script:** `analysis/phase4/agentworld_base_l1l3.py` (sha256 `f2afd994…`; the L2 comparison function was
  extended before L2 ran, and the L1 code path is unchanged).
- **How every network read works:**
  - an HTTP `Range` request, streamed;
  - **refused unless the server answers 206 with exactly the requested length**, so a server that ignored Range
    could not make it download a shard;
  - the budget is checked before each request;
  - each request is logged with its range, size and sha256 of the bytes in
    `analysis/phase4/agentworld_base_l1l3/requests.jsonl` (630 requests, sha256 `1a456139…`).
- No temporary file was written: the data stayed in memory, and only reports were written, in
  `analysis/phase4/agentworld_base_l1l3/`. `/home` had 77.4 GB free before the run.

| phase | what was read | bytes | budget |
|---|---|---:|---|
| L1 | 14 shard headers (8-byte length + header JSON), `model.safetensors.index.json`, `config.json` of the Base; 14 HEAD requests without body | 413 959 | headers only |
| L2 | 228 small tensors of the Base | 2 325 120 | < 10 MB ✔ |
| L2 | the same 228 tensors of Qwen3.6, for the comparison | 2 315 520 | (kept under the same cap) |
| L3 | 40 experts of the Base (`gate_up_proj[e]` + `down_proj[e]`) | 251 658 240 | 270 000 000 ✔ |
| L3 | the same 40 experts of Qwen3.6, for the comparison | 251 658 240 | 270 000 000 ✔ |
| **total network** | | **508 371 079** | |

AgentWorld's tensors were read locally. The Qwen3.6 reads were needed because the earlier reports kept
statistics, not weights.

## 3. L1 — headers and structural compatibility [V]

- Output: `analysis/phase4/architectures/Qwen__Qwen3.5-35B-A3B-Base.arch.json` (new file, sha256 `c0e647de…`) and
  `l1_report.json` (`7c82f24e…`).
- **The Base holds 1811 tensors:**
  - 692 text tensors under `model.language_model.`;
  - plus the vision tower (`model.visual.*`), the MTP head (`mtp.*`) and `lm_head.weight`.
- Its config gives 40 layers (3 DeltaNet + 1 full attention, repeated), hidden size 2048, 256 experts, 8 active,
  expert width 512: the same as Qwen3.6 and AgentWorld.
- **Text tensors:** 692 names in common with Qwen3.6 and with AgentWorld, **no shape mismatch**, no name missing on
  either side.
- **dtype:** 632 BF16 and 60 F32 in the Base.
  - The 60 F32 tensors are `linear_attn.A_log` and `linear_attn.norm.weight` of the 30 DeltaNet layers.
  - **Qwen3.6 and AgentWorld store exactly those 60 tensors as BF16.** All other dtypes agree.
  - This is a shared post-processing step of the two derived checkpoints [V], and a first sign that they share
    more with each other than with the published Base [I].

## 4. L2 — small tensors (all layers) [V]

- Output: `l2_report.json` (`f6494bfb…`), with the sha256 of every tensor of each model.
- **Method:**
  - *bit-identical* = same dtype and identical raw bytes;
  - *numerically equal* = identical values after exact decoding to float64;
  - for F32 against BF16, also *equal after rounding F32 to BF16* (round to nearest even);
  - otherwise only *similar*, with relative difference ‖a − b‖/‖b‖.

| tensor (count) | AgentWorld vs Qwen3.6: bit-identical / rel. diff (median) | Base vs Qwen3.6: bit-identical / rel. | Base vs AgentWorld: bit-identical / rel. |
|---|---|---|---|
| `linear_attn.dt_bias` (30, BF16 in all) | **17** / 0.0000 | 8 / 0.0001 | 8 / 0.0001 |
| `linear_attn.A_log` (30; F32 in the Base) | **8** / 0.0001 | 0 (0 after rounding) / 0.0021 | 0 (0 after rounding) / 0.0020 |
| `input_layernorm` (40) | 0 / 0.0065 | 0 / 0.0354 | 0 / 0.0331 |
| `post_attention_layernorm` (40) | 0 / 0.0055 | 0 / 0.0180 | 0 / 0.0184 |
| `linear_attn.norm` (30; F32 in the Base) | 0 / 0.0014 | 0 / 0.0043 | 0 / 0.0042 |
| `self_attn.q_norm` (10) | 0 / 0.0034 | 0 / 0.0246 | 0 / 0.0246 |
| `self_attn.k_norm` (10) | 0 / 0.0032 | 0 / 0.0243 | 0 / 0.0243 |
| `linear_attn.conv1d` (30) | 0 / 0.0094 | 0 / 0.0243 | 0 / 0.0217 |

**Question 1: are the tensors bit-identical between AgentWorld and Qwen3.6 also identical in the Base? Only
partly [V].**
- **`dt_bias`:** of the 17 layers where AgentWorld = Qwen3.6, the Base equals both in **8**.
  - In the other **9**, AgentWorld and Qwen3.6 still agree bit for bit, but the Base differs in 1–2 of the 32
    values (93.8–96.9 % of elements equal, largest difference 0.0005–0.0078).
- **`A_log`:** in the 8 layers where AgentWorld = Qwen3.6, the Base's F32 values do not equal them even after
  rounding to BF16.
- Every other small tensor: AgentWorld and Qwen3.6 are 3–6 times closer to each other than either is to the Base.

## 5. L3 — 40 experts of layers 30–39 [V on the sample]

- **Sampling,** fixed in `analysis/phase4/agentworld_base_l1l3/SAMPLING.md` before any L3 read (sha256 `88d21fb9…`):
  - e = (37·L + d) mod 256, d ∈ {0, 64, 128, 192}, L = 30…39;
  - the same formula as T0-c2 and V2, chosen there before any result;
  - for each expert, gate (rows 0–511), up (rows 512–1023) and down;
  - 120 matrices per model.
- Output: `l3_report.json` (`90c84aba…`), with the sha256 of every slice of every model.
- **No slice is bit-identical between any two models.** Only 0.6–0.7 % of elements coincide.

Relative difference ‖x − y‖/‖y‖ and cosine, median [min–max] over the 40 experts:

| matrix | Base vs Qwen3.6 | Base vs AgentWorld | AgentWorld vs Qwen3.6 |
|---|---|---|---|
| gate | 0.283 [0.212–0.385], cos 0.961 | 0.276 [0.205–0.380], cos 0.963 | **0.064** [0.050–0.081], cos 0.998 |
| up | 0.290 [0.212–0.405], cos 0.959 | 0.283 [0.206–0.400], cos 0.961 | **0.066** [0.053–0.083], cos 0.998 |
| down | 0.271 [0.188–0.379], cos 0.965 | 0.265 [0.182–0.375], cos 0.966 | **0.067** [0.050–0.083], cos 0.998 |

Task vectors from the Base (τ_AW = AW − Base, τ_36 = Q36 − Base, sizes relative to ‖Base‖), median [min–max]:

| matrix | ‖τ_AW‖ | ‖τ_36‖ | cos(τ_AW, τ_36) | projection of τ_AW on τ_36 | ‖Δ_current‖ = ‖AW − Q36‖ | ‖Δ_current‖ / ‖τ_AW‖ |
|---|---|---|---|---|---|---|
| gate | 0.268 [0.197–0.382] | 0.275 [0.203–0.386] | **0.974** [0.954–0.986] | 0.953 | 0.062 | 0.23 [0.17–0.31] |
| up | 0.277 [0.201–0.400] | 0.283 [0.206–0.403] | **0.972** [0.952–0.986] | 0.948 | 0.065 | 0.24 [0.17–0.32] |
| down | 0.259 [0.177–0.370] | 0.264 [0.183–0.372] | **0.968** [0.952–0.983] | 0.943 | 0.065 | 0.26 [0.18–0.32] |

Per layer (medians of 4 experts; gate / up / down):

| L | ‖τ_AW‖ | ‖τ_36‖ | cos(τ_AW, τ_36) | ‖Δ_current‖ |
|---|---|---|---|---|
| 30 | 0.256 / 0.271 / 0.261 | 0.261 / 0.277 / 0.267 | 0.973 / 0.971 / 0.969 | 0.066 / 0.067 / 0.069 |
| 31 | 0.312 / 0.322 / 0.309 | 0.318 / 0.326 / 0.314 | 0.978 / 0.977 / 0.975 | 0.061 / 0.063 / 0.063 |
| 32 | 0.316 / 0.312 / 0.290 | 0.322 / 0.319 / 0.296 | 0.973 / 0.973 / 0.970 | 0.072 / 0.071 / 0.071 |
| 33 | 0.276 / 0.281 / 0.244 | 0.282 / 0.287 / 0.250 | 0.974 / 0.973 / 0.967 | 0.064 / 0.067 / 0.064 |
| 34 | 0.310 / 0.308 / 0.279 | 0.315 / 0.314 / 0.286 | 0.977 / 0.977 / 0.972 | 0.063 / 0.066 / 0.065 |
| 35 | 0.268 / 0.289 / 0.278 | 0.273 / 0.295 / 0.284 | 0.974 / 0.974 / 0.970 | 0.061 / 0.064 / 0.065 |
| 36 | 0.241 / 0.238 / 0.221 | 0.247 / 0.245 / 0.229 | 0.971 / 0.969 / 0.966 | 0.061 / 0.062 / 0.062 |
| 37 | 0.261 / 0.260 / 0.251 | 0.269 / 0.268 / 0.259 | 0.969 / 0.967 / 0.963 | 0.067 / 0.070 / 0.070 |
| 38 | 0.256 / 0.245 / 0.234 | 0.263 / 0.253 / 0.242 | 0.974 / 0.970 / 0.966 | 0.060 / 0.062 / 0.061 |
| 39 | 0.250 / 0.242 / 0.213 | 0.255 / 0.247 / 0.219 | 0.974 / 0.972 / 0.966 | 0.051 / 0.055 / 0.054 |

**Decomposition [V, computed from the measured norms, cosines and projections].** Write τ_AW = p·τ_36 + τ_AW⊥,
with p the projection (0.94–0.95). Then:

```
Δ_current = AW − Q36 = τ_AW − τ_36 = τ_AW⊥ + (p − 1)·τ_36      (the two terms are orthogonal)
‖τ_AW⊥‖ ≈ 0.061–0.063 of ‖Base‖ ;  ‖(p − 1)·τ_36‖ ≈ 0.012–0.013
share of ‖Δ_current‖² that is orthogonal to τ_36: median 0.95–0.96 (minimum 0.91)
```

## 6. Answers to the owner's questions

1. **Bit-identical small tensors.** Only partly [V].
   - Of the 17 `dt_bias` layers identical between AgentWorld and Qwen3.6, 8 are identical in the Base as well.
   - In the other 9, AgentWorld and Qwen3.6 share values the Base does not have.
   - None of the 8 shared `A_log` tensors matches the Base, even after rounding.
2. **Closer to Qwen3.6 or to AgentWorld?** Neither, materially [V].
   - The Base is about 27–29 % from both, and the two are 6.4–6.7 % from each other.
   - In 120/120 matrices the Base is marginally closer to AgentWorld: 0.276 against 0.283 for gate.
3. **How much they differ:** tables in §5.
   - In the band, Base ↔ Qwen3.6 and Base ↔ AgentWorld are about 0.26–0.29 (cos 0.96).
   - AgentWorld ↔ Qwen3.6 is about 0.064 (cos 0.998).
   - It is fairly uniform across layers, lowest in layer 39, and similar for gate, up and down.
4. **Common ancestor and the declared provenance?**
   - **Common ancestor: yes [V/I].** The two models moved from the Base in nearly the same direction (cos 0.97) and
     by nearly the same amount. They share bit-identical values (`dt_bias` in 9 layers) and a dtype conversion
     (60 tensors F32 → BF16) that the Base does not have.
   - **Declared provenance:** compatible only if Qwen3.5-35B-A3B-Base is the *root* and AgentWorld's line passed
     through a post-Base state shared with Qwen3.6 [I].
   - It is not compatible with "AgentWorld = the published Base + an independent CPT/SFT/RL" alone. Independent
     training would not reproduce Qwen3.6's exact `dt_bias` values where they differ from the Base [I].
   - Which shared state it was (an internal Qwen3.5 or Qwen3.6 checkpoint) cannot be told from weights [H].
5. **Does F-A isolate a larger delta than F-B?** Yes, much larger [V].
   - ‖τ_AW‖ is about 0.26–0.28 of the weights' norm, about 4 times ‖Δ_current‖ (0.062–0.065).
   - About 95 % of τ_AW (projection 0.94–0.95, cos 0.97) lies along Qwen3.6's own task vector τ_36.
6. **Is F-A preferable to F-B?** No, F-A as written is not supported by these data [V/I].
   - W' = W_base + λ·τ_AW adds to Qwen3.6, which already contains τ_36, a vector that is 95 % the same direction.
     At λ = 1 the band would move about 26 % further along the shared direction: roughly Base + 2·τ, an
     extrapolation far outside both models, i.e. double counting.
   - The AgentWorld-*specific* part, τ_AW⊥ (about 6.1–6.3 %), is already about 95 % of Δ_current's energy. So F-B,
     the current formula, is nearly F-A with the shared part removed: F-B ≈ τ_AW⊥ − 0.05·τ_36.
   - The only extra, under F-B at λ = 1, is a 5 % reduction of the shared component, about 1.2–1.3 % of the
     weights.
   - **The data favour F-B, or an explicitly orthogonalised F-A (τ_AW⊥), over plain F-A.** The two differ by about
     1.3 % of the weights.
   - Whether either delta is *useful* is not addressed by these data. Isolating a delta mathematically does not
     make it useful.
7. **Consequences for V2 and λ:**
   - **V2 stays valid for F-B:** it measured Q8_0 survival of exactly Δ_current.
   - For plain F-A, V2 would not apply: deltas about 4 times larger. The grid {0.5, 1.0} would mean adding 13–27 %
     of the weights, so it would have to be redesigned (L4).
   - For an orthogonalised F-A, the magnitude is close to Δ_current (6.1–6.3 % against 6.2–6.5 %). V2's survival
     figures are indicative but not measured for that direction (L4 would measure them).
   - **No λ was changed and V2 was not repeated.**

## 7. Limits

- 40 of 2560 experts in the band (1.6 %), 4 per layer, fixed indices. **Not generalised to all 256 experts per
  layer.** The per-layer spread is shown.
- Layers 30–39 only, for experts. Small tensors cover all layers.
- Weight-level geometry only: no activations, no routing, no functional measurement.
- The Base is the published checkpoint. Whether AgentWorld's training started from these exact bytes remains a
  card claim, and the L2 evidence points to an intermediate shared with Qwen3.6 [I].
- Qwen3.6 was read at the revision used by the specification; all its revisions carry the same weights.

## 8. Implications for F-A and F-B, and recommendation

| option | what it transfers (layers 30–39 experts) | supported by L1–L3? |
|---|---|---|
| F-B (current formula, relabelled as an interpolation) | ≈ the AgentWorld-specific component (95 % of its energy) minus 5 % of the shared Base→Qwen3.6/AgentWorld direction at λ = 1 | **yes**, as a weight-level description; V2 applies |
| F-A, plain: W_base + λ(W_AW − W_Base) | the whole shared training again (≈ 26 % of the weights, 95 % already in Qwen3.6) plus the specific part | **no**: double counting, an extrapolation far outside both models |
| F-A, orthogonalised: W_base + λ·τ_AW⊥ | the AgentWorld-specific component only (≈ 6.1–6.3 %) | possible; differs from F-B by ≈ 1.3 %; needs the Base slices at build time (more network reads) and an L4-style survival check |

**Recommendation for the next step (the owner decides):**
- Keep F-B as the working formula, relabelled as "interpolation towards AgentWorld's experts", for a possible
  t1a-spec-v2.
- Record in an erratum that L1–L3 show Δ_current to be about 95 % AgentWorld-specific in the band sample.
- Plain F-A should not be used.
- Orthogonalised F-A is a variant to consider only if the owner wants the shared component left untouched
  exactly. Its expected difference from F-B, about 1.3 % of the weights, is smaller than the Q4 error of the base
  (about 7 %).
- None of this shows that the transfer helps. That needs C8 and T1-a on DEV, each with its own authorisation.

## 9. Reproduction and hashes

| file | sha256 |
|---|---|
| `analysis/phase4/agentworld_base_l1l3.py` | `f2afd9947afe3adc85e4af75e796ace54bd7209e963ad160a510179e475cfa94` |
| `analysis/phase4/architectures/Qwen__Qwen3.5-35B-A3B-Base.arch.json` | `c0e647de6358eda6c5e4549f67ec4da83918250dcd7eebbba429afc7e669227d` |
| `analysis/phase4/agentworld_base_l1l3/SAMPLING.md` | `88d21fb9e9f2902b092c15550ab56e530657cd1c34ff427436f9b69e516a5b41` |
| `analysis/phase4/agentworld_base_l1l3/l1_report.json` | `7c82f24e6678571a30446ad3237e3020c71bcebbdd5292d4c7154360f98f0878` |
| `analysis/phase4/agentworld_base_l1l3/l2_report.json` | `f6494bfb91c7b195342950831fba50549087ba67e0d36080de12ccac9ec97bd3` |
| `analysis/phase4/agentworld_base_l1l3/l3_report.json` | `90c84aba0c8ea22d3da503fc6ebe9fc335db22cf5f540ac2655072553042f5ac` |
| `analysis/phase4/agentworld_base_l1l3/requests.jsonl` (630 requests) | `1a456139a9a9ade3a7ecd89f4033bc17cf4844bceaa44ebb6e9247d8ec6fe309` |

Commands:
```
python analysis/phase4/agentworld_base_l1l3.py l1
python analysis/phase4/agentworld_base_l1l3.py l2
python analysis/phase4/agentworld_base_l1l3.py l3
```
(l1 refuses to overwrite an existing arch JSON; l3 refuses to run without `SAMPLING.md`.)

Work stops here until a new explicit authorisation.
