# Phase 4 — T1-a specification, FROZEN (t1a-spec-v1, 2026-11-17)

Authorised by the owner on 2026-11-17 ("I0 e congelamento della specifica T1"):
- I0 on the real base, read only;
- this specification and its freeze.

**Not authorised and not done:**
- building C8 or T1-a, i.e. any conversion, GGUF or Janas file;
- applying the transplant or `gguf_patch.py` to a real checkpoint, or changing any weight;
- benchmarks of variants, T0-d, routing capture, REAP, held-out runs;
- moving or deleting files.

The frozen Phase 4 plan is unchanged (`sha256sum -c FROZEN_phase4-plan.sha256`: 0 mismatches). Machine-readable
twin: `phase4/specs/t1a_spec_v1.json`. Freeze: `FROZEN_t1-spec-v1.sha256` (§12).

Evidence labels:
- **[V]** verified;
- **[C]** computed from verified sizes;
- **[E]** estimate;
- **[I]** inference.

**Synthetic tests and weight-level measurements are not evidence of functional transfer.**

---

## 1. I0 result: PASS [V]

`analysis/phase4/t1_i0_identity.py` reads only, with gguf-py's reader and sha256 (`gguf_patch.py` was not applied).
It ran in 82 s under `MemoryMax=3G`, at low CPU and I/O priority. Record:
`analysis/phase4/t1_i0/base_identity.json`, sha256 `c846bd40e27b6f549c75b3e22d9965646340ebae11f13632f39de91c118e5654`.

| check | result |
|---|---|
| sha256 of the whole GGUF | `17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5` |
| equals the Hub's published LFS sha256 at the pinned revision (saved at download in `api.json`) | **yes** |
| equals the local `sha256.txt` (written at download, 2026-11-14) | **yes** |
| size equals the published size | **yes**, 21 166 759 072 bytes |
| `api.json` revision equals the pinned revision | **yes**, `860d616938187b0a7fb2dfcb24d07911b6364904` |
| file modification time | 2026-11-14 12:17:14 (the download), unchanged during the check |
| tensors and types | 733 (Q4_K 371, Q6_K 61, F32 301), alignment 32 |
| layout: every tensor at the packed, aligned position in data order | **yes**: 0 exceptions, 0 trailing bytes |
| padding bytes (between the tensor infos and the data) | 19 bytes, **all zero** |
| sha256 of each of the 733 tensors | recorded (`tensor_sha256`), the reference for "unchanged tensors byte for byte" |
| Janas file `model.jns` | sha256 `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d` = `model.jns.sha256`; 21 167 374 336 bytes |

**No-op behaviour:**
- Proven on synthetic files only. `gguf_patch` with no operation gives a byte-identical file, written or
  hash-only (11/11 tests).
- On the real base it was **not** run, as instructed.
- The read-only layout check shows that the base meets the conditions under which the writer reproduces it: packed
  and aligned data, zero padding, no trailing bytes.
- The real no-op (I0-run: the tool's output stream must hash to `17409d9b…`, with no file written) remains a step
  to authorise, and is the first step of any build (§7).

## 2. Exact identification of the original checkpoint [V]

**The T1 base is the file every Phase 4 baseline was measured on.** The owner's briefs call it "Qwen3.6-35B-A3B
originale": T0-a, agent-dev-24-v1, code-hard-v1, ctx32k-dev-v2 and reason-dev-v1.

- **What it is:**
  - an i1 (imatrix) Q4_K_M quantisation by mradermacher of `huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated`, an
    abliterated Qwen3.6-35B-A3B;
  - Apache-2.0;
  - architecture `qwen35moe`, 40 layers, 256 routed experts, 8 active.
- **What it is not:** the official Qwen BF16 checkpoint. The official Qwen3.6-35B-A3B is used only as the
  *reference* W_reference, by byte range at revision `345d467b117d1fd5eda9b879a5988de9ae5f47a7`; all four
  published revisions carry the same weights (REASONING_EFFICIENCY_TRANSFER §15b).

| role | identity |
|---|---|
| base (runs, is patched) | `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`, `mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF@860d616938187b0a7fb2dfcb24d07911b6364904`, 21 166 759 072 bytes, sha256 `17409d9b…f34b5` |
| base, Janas form (what the benchmarks ran) | `…/model.jns`, 21 167 374 336 bytes, sha256 `da1fc9d1…8d37d` |
| donor | `Qwen/Qwen-AgentWorld-35B-A3B@60d2b0434a53d2e62a7c00a489586815d94ebffb`, BF16, 21 shards, local on `QWSE_DATA`, 35/35 files verified (PHASE4_T0B_INTEGRITY.md) |
| reference | `Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7`, BF16, HTTP byte range, never stored; tensor offsets from `analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json` (sha256 `0d806516…`) |

## 3. Hashes and sizes [V]

| object | bytes | sha256 |
|---|---:|---|
| base GGUF | 21 166 759 072 | `17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5` |
| base JNS | 21 167 374 336 | `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d` |
| the 30 target tensors (`blk.30–39.ffn_{gate,up,down}_exps.weight`) | 10 = gate, 10 = up (Q4_K, 150 994 944 each); 10 = down (Q6_K in 31, 34–39: 220 200 960; Q4_K in 30, 32, 33: 150 994 944) | per tensor in `base_identity.json` → `t1a_target_tensors` |
| donor shards holding layers 30–39 | `model-00016…00021-of-00021.safetensors` | per shard in `analysis/phase4/t0b_agentworld_integrity.json` (sha256 `e7f0875a…`) |
| reference shards holding layers 30–39 | `model-00020…00026-of-00026.safetensors` | LFS hashes in the arch JSON; byte ranges recorded per expert at build time |

## 4. Mathematical specification

For every layer L ∈ {30, …, 39}, expert e ∈ {0, …, 255} and matrix m ∈ {gate, up, down}:

```
B   = deq(W_base[L,e,m])                       float32, from the GGUF block bytes of expert e
                                               (gate, up: Q4_K; down: Q6_K or Q4_K)
Δ   = W_donor[L,e,m] − W_reference[L,e,m]      both BF16 → float32, the same index e
W'  = B + λ · Δ                                λ ∈ {0.5, 1.0} (T1-a); λ ignored in C8, where W' = B
out = Q8_0(W')                                 ggml_quantize_chunk(GGML_TYPE_Q8_0), rows of 2048 (gate/up) or
                                               512 (down) values, blocks of 32, no imatrix
```

- **Orientation:**
  - GGUF stores each expert row-major, as [rows, cols] = [512, 2048] for gate and up, and [2048, 512] for down;
  - the ggml dims are [2048, 512, 256] and [512, 2048, 256];
  - HF stores `gate_up_proj[e]` as [1024, 2048] and `down_proj[e]` as [2048, 512];
  - no transposition is needed.
- **Deterministic:** the same inputs give the same bytes (synthetic determinism test). The base's abliteration and
  i1 quantisation error stay in B. At λ = 1, W' is the base plus AgentWorld's whole fine-tuning change; it is not
  AgentWorld's expert.
- **Router (`ffn_gate_inp`, F32):** original, copied byte for byte. The shared expert, attention, DeltaNet, norms,
  embeddings and output head are never touched.

## 5. Complete tensor mapping

For each L in 30…39 (GGUF ← HF; the donor and the reference use the same HF names):

| GGUF tensor (base and output) | rows of the HF tensor | donor shard (AgentWorld) | reference shard (Qwen3.6) |
|---|---|---|---|
| `blk.L.ffn_gate_exps.weight`, expert e | `model.language_model.layers.L.mlp.experts.gate_up_proj[e, 0:512, :]` | see below | see below |
| `blk.L.ffn_up_exps.weight`, expert e | `…experts.gate_up_proj[e, 512:1024, :]` | | |
| `blk.L.ffn_down_exps.weight`, expert e | `…experts.down_proj[e, :, :]` | | |

| L | donor shard (gate_up, down) | reference shard (gate_up / down) | base down type |
|---|---|---|---|
| 30 | 00016-of-00021 | 00020 / 00021-of-00026 | Q4_K |
| 31 | 00017 | 00020 / 00020 | Q6_K |
| 32 | 00017 | 00022 / 00022 | Q4_K |
| 33 | 00018 | 00022 / 00022 | Q4_K |
| 34 | 00018 | 00023 / 00023 | Q6_K |
| 35 | 00019 | 00023 / 00023 | Q6_K |
| 36 | 00019 | 00024 / 00024 | Q6_K |
| 37 | 00020 | 00024 / 00024 | Q6_K |
| 38 | 00020 | 00025 / 00025 | Q6_K |
| 39 | 00021 | 00025 / 00026 | Q6_K |

How the mapping was verified [V, sample]:
- Same index: in T0-c the base's experts matched the official ones at the same index (cosine 0.997), against 0.02
  at other indices.
- Gate/up split and matrix pairing:
  - V1 measured base against official per matrix on 40 experts of layers 30–39: gate 0.073, up 0.073, down 0.029
    relative difference;
  - a swapped or misaligned pairing would give a difference of the order of 1.4.

**Everything else (703 tensors) is unchanged byte for byte.** That covers the router of every layer, all layers
0–29, and in layers 30–39 everything except the three routed-expert matrices.

## 6. Quantisation per layer

| layers | matrices | base type | T1-a and C8 output type | preservation |
|---|---|---|---|---|
| 0–29 | all | as in the base | as in the base | **bit for bit** (sha256 per tensor against `base_identity.json`) |
| 30–39 | router, shared expert, attention or DeltaNet, norms | as in the base | as in the base | **bit for bit** |
| 30–39 | `ffn_gate_exps`, `ffn_up_exps` | Q4_K | **Q8_0** | **re-encoded**: not bit-identical, see below |
| 30–39 | `ffn_down_exps` | Q6_K (31, 34–39) or Q4_K (30, 32, 33) | **Q8_0** | **re-encoded** |

Why whole matrices [V]:
- A GGUF tensor, and a Janas layer (`struct janas_jns_layer`), has one type for all 256 experts.
- In T1-a every expert of layers 30–39 is modified, so no expert there is "unchanged".
- In C8 every expert keeps its **values up to Q8_0 re-encoding**, but not its bytes.

**Conservation of values against conservation of bytes:**
- *Bit for bit*: the same bytes. This holds for 703 tensors, checked by sha256.
- *Values preserved within re-encoding*: in C8, deq(out) differs from deq(base) by the Q8_0 rounding of the base
  values. V1 measured this:
  - drift 0.53–0.63 % of the norm on 40 experts per matrix;
  - expert output cos 1.0000 and relative error 0.9 % on Gaussian probes;
  - this is 13 times smaller than the base's own Q4 error against the official weights.
- *Intended change preserved*: in T1-a, V2 measured that Q8_0 keeps λΔ for gate, up and down separately:
  - retention 1.000;
  - cos 0.973 (λ 0.5) and 0.993 (λ 1.0).
  - Limits:
    - 4 of 256 experts per layer;
    - Gaussian probes, not real activations;
    - only layers 30–39;
    - weights, not capability.

## 7. Definitions of I0, C8 and T1-a

Common to all four:
- The input is the base GGUF, checked by sha256 before reading.
- Outputs go in new directories under `models/phase4/t1/`. They are written as `.partial`, renamed when complete;
  existing files are refused.
- `gguf_patch` runs with `allow_real=True`, only after authorisation.
- `MemoryMax` scope, after `wait_idle.sh`, one at a time.

| config | operations | output | expected size | checks before acceptance |
|---|---|---|---|---|
| **I0-run** (identity) | none | none (hash only) | 0 bytes written | output stream sha256 == `17409d9b…` |
| **C8** (re-quantisation only) | `requant` on layers 30–39, gate/up/down, Q8_0 | `models/phase4/t1/c8/model.gguf` + `.patch.json`, then `model.jns` | GGUF **24 708 848 800** [C]; JNS about 24.71 GB [E: 21 167 374 336 + 3 542 089 728] | (a) `verify` ok; (b) the 703 unchanged tensors' sha256 equal `base_identity.json`; (c) 30 tensors of type Q8_0; (d) exact size; (e) 16 sampled experts per layer: drift ≤ 1 % per matrix; (f) `jns_check` ok |
| **T1-a λ=0.5** | `delta`, λ 0.5, layers 30–39, all experts, gate/up/down, Q8_0 | `models/phase4/t1/t1a_l050/…` | as C8 | (a)–(d), (f), plus (g) 16 sampled experts per layer recomputed independently from the sources, Q8_0 bytes identical (sha256); (h) landed change against λΔ: retention 0.99–1.01, cos ≥ 0.94 per matrix |
| **T1-a λ=1.0** | as above, λ 1.0 | `models/phase4/t1/t1a_l100/…` | as C8 | as λ 0.5, with cos ≥ 0.98 |

- Sampled experts for (e), (g) and (h): (37·L + 16·k) mod 256, k = 0…15, per layer, fixed now.
- The (h) thresholds sit just below V2's minima (0.956 and 0.988).
- Expert correspondence is checked by (g):
  - the bytes of expert e in the output must equal Q8_0(deq(base e) + λ(donor e − reference e)), recomputed
    outside the tool;
  - the manifest's per-expert input and output hashes bind every expert to its index.

## 8. Disk space and memory (strategy S1: `/home` only)

- Free space now (read only, 2026-11-17): **/home 77.46 GB**, / 16.04 GB, QWSE_DATA 11.22 GB (not used).
- It must be re-checked immediately before any conversion.

| step | /home peak | after the step | notes |
|---|---:|---:|---|
| I0-run | 0 | 77.46 GB | reads 21.2 GB |
| C8 build: GGUF | +24.71 GB | 52.75 GB | |
| C8 `gguf2jns` | +24.71 GB | **28.0 GB** | peak for one variant; both files present |
| a second variant (T1-a λ 0.5) while C8 is kept | +49.4 GB | **−21.4 GB: does not fit** | needs the removal of temporary files, authorised file by file (S1) |

Under S1, one variant at a time:
1. build the GGUF and its JNS, and verify;
2. delete the GGUF (authorised per file) once the JNS is verified and the GGUF is shown to be rebuildable bit for
   bit (manifest sha256);
3. keep at most two JNS files at once (2 × 24.7 GB leaves about 28 GB).

The ThinkPad is not used.

Memory and other resources [E]:
- The build works one expert at a time: float32 work arrays of about 30 MB, and the base file is memory-mapped.
  Peak RSS is expected under 1.5 GB; the build runs with `MemoryMax=4G`.
- The donor is read from USB at about 230 MB/s (measured).
- The reference is streamed at 27–48 MB/s: 1.61 GB per layer, **16.1 GB per λ pass**, so about 32 GB of network
  reads for both λ. C8 needs none.
- `gguf2jns` streams: memory small, 2–5 min.
- Build time: 15–30 min per λ pass, network-bound; C8 under 10 min.
- No temporary files beyond the `.partial` output and the optional backup.

## 9. Backup, integrity and rollback

- **The base is never written:** opened read-only, and its sha256 is checked before and after each build.
- **Backup:**
  - the base pair (GGUF and JNS) is the backup;
  - `gguf_patch`'s optional per-tensor backup (30 tensors, 5.0 GB) is **not** proposed under S1: the base file
    itself holds those bytes;
  - `rollback` (tested on synthetic files) is used only if the base were lost.
- **Integrity per variant:** `<out>.patch.json` records:
  - the spec sha256, the tool and library sha256, and the base sha256;
  - per tensor, the type in and out and the output sha256;
  - per expert of each rewritten tensor, the sha256 of the input and output bytes;
  - the output sha256 and size.
  - `verify` re-reads base and output independently.
  - The JNS sha256 and the `jns_check` result are recorded next to it.
- **Reversibility:** a variant is a new file. Removing it (with authorisation) leaves the project as before, and it
  is rebuildable from the spec plus the pinned inputs, verified by sha256.
- **Donor and reference:**
  - the AgentWorld shards are re-checked (`sha256sum -c`, 5 min) before each build;
  - the reference is read from the pinned revision; the sha256 of every byte range read is recorded in the
    manifest's sources section.

## 10. Risks and missing verifications

**Risks:**
1. **Functional transfer is unproven.** Synthetic tests and V1/V2 measure weights. AgentWorld is a world model
   [C, model card]; it may simulate tool output instead of acting (leakage guard, evaluation G2).
2. **Re-encoding confound:** C8 isolates it. If C8 alone moves DEV results, T1-a is judged against C8 as well as
   against the base.
3. **Speed:** 18 % more expert bytes per token, so an estimated ~6.0 tok/s at 32k against the base's 6.3 [E].
   The expert set grows to 23.05 GB, so cache misses rise, and Janas's GPU path for Q8_0 experts is untiled
   (prefill). **T1-a moves away from the 7 tok/s target, not towards it.**
4. **Protected abilities:** deep layers may also carry language and format behaviour [I].
   - Correct refusals are 0/20 in the base, a safety limitation, not claimed preserved or fixed.
   - Thinking budget: the base already hits the 4352-token cap in 52/96 reason-dev attempts.
5. **Disk margin:** about 28 GB on /home during an evaluation. The free space has already fallen by 8 GB because
   of other work.
6. **Tool risk:**
   - The donor and reference adapter of `gguf_patch` (safetensors → `.matrix(L, e, m)` with a per-expert cache)
     is not written yet.
   - It must be written and tested on synthetic checkpoints, and its output is cross-checked by (g).

**Missing verifications** (PHASE4_T1_PREP_RESULTS §3 lists them in full):

| id | check | when |
|---|---|---|
| I0-run | the tool's no-op on the real base, hash only | first step of a build authorisation |
| Q1 | a larger read-only sample, 16 experts per layer | optional, before the build |
| Q2 | errors on real activations | needs T0-d |
| Q3, Q4 | C8 and T1-a at model level: DEV, KLD | after the builds |
| Q7 | Janas's numerics on Q8_0 expert matrices, CPU and GPU | `gpu_check`, then the first variant |
| V5 | `gguf2jns` and `jns_check` on a Q8_0-expert GGUF | first build |
| V6 | `gguf2jns` of the unchanged base reproduces `da1fc9d1…` | before comparing JNS files: hash only, needs authorisation |

## 11. Authorisations needed for the next phase (each separate)

| # | what |
|---|---|
| 1 | writing and testing the donor/reference adapter for `gguf_patch` on synthetic checkpoints |
| 2 | I0-run on the real base (hash only, no file) and V6 (`gguf2jns` of the base, hash only, if feasible without writing) |
| 3 | **C8 build:** conversion, GGUF and JNS creation in `models/phase4/t1/c8/`, under S1, after re-checking space |
| 4 | **T1-a builds (λ 0.5, then λ 1.0):** weight modification, about 16 GB of byte-range reads per λ, under S1 |
| 5 | per-file deletion of temporary GGUFs once their JNS are verified (S1) |
| 6 | evaluation of C8 and T1-a on the DEV gates G0–G3 (PHASE4_T1_PREPARATION §5) |
| 7 | later: T0-d, REAP A/B (A = REAP → transplant, B = transplant → REAP recomputed), held-out confirmation |

## 12. Freeze

`FROZEN_t1-spec-v1.sha256` holds the sha256 of:
- this document and `phase4/specs/t1a_spec_v1.json`;
- the I0 record and script;
- `gguf_patch.py` and its tests;
- the V1/V2 script and report;
- the AgentWorld integrity report and the reference arch JSON;
- the quantiser library, `gguf2jns`, `jns_check` and `janas-server`;
- the base pair (recorded hashes, not re-read).

Any later change to these files makes `sha256sum -c` fail and requires a new specification version.

Work stops here until a new explicit authorisation.
