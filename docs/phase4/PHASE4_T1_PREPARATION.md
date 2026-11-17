# Phase 4 — T1 preparation: resources, disk strategy, transplant proposal, quantisation and validation plan

Date: 2026-11-16. Planning only, at the owner's request of 2026-11-16.
- No checkpoint was converted, no GGUF or variant was created, no weight was modified.
- No inference or benchmark was started, nothing was downloaded, moved or deleted.
- Every measurement below is a read-only inspection: `df`, `du`, file listings, GGUF and safetensors headers, and
  source code.
- The frozen Phase 4 plan is unchanged: `sha256sum -c FROZEN_phase4-plan.sha256` reports 0 mismatches.

**Update (2026-11-16, second round):** results of the authorised activities are in PHASE4_T1_PREP_RESULTS.md:
V1 and V2 done, missing baselines running, patch tool on synthetic models, REAP convention corrected, disk
strategy S1 chosen by the owner.

Evidence labels:
- **[V]** verified now or in an earlier verified step, with the source named;
- **[C]** claim from a model card or documentation;
- **[E]** estimate, with its basis;
- **[I]** inference or hypothesis.

---

## 1. Verified state of the resources

### 1.1 Filesystems (2026-11-16, `df -B1`) [V]

| filesystem | device | size | free | use for T1 |
|---|---|---:|---:|---|
| `/` | NVMe p2, ext4 | 49.4 GB | 16.0 GB | system only; not for models |
| `/home` | NVMe p3, ext4 | 452.2 GB | **85.8 GB** | the evaluated variant must live here, because Janas streams experts from disk and a USB disk would distort the speed figures |
| `$QWSE_DATA` | Patriot P210 128 GB, **USB**, ext4 | 125.4 GB | **11.2 GB** | holds AgentWorld BF16 |
| ThinkPad `/home`, over ssh | remote | 420.9 GB | **176.0 GB** | verified archive (`~/Progetti/QWSE_archive`, 176.4 GB used) |

- RAM: 16.1 GB total, 11.0 GB available now.
- Swap: 12.3 GB of zram, 3.0 GB in use now.

### 1.2 Location and size of the files involved [V]

| item | path | bytes | hash or revision |
|---|---|---:|---|
| Base GGUF: Huihui-Qwen3.6-35B-A3B-abliterated i1-Q4_K_M | `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/…i1-Q4_K_M.gguf` (/home) | 21 166 759 072 | sha256 `17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5`; repository `mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF` at revision `860d616938187b0a7fb2dfcb24d07911b6364904` (LFS sha256 equal) |
| Base Janas file | same folder, `model.jns` | 21 167 374 336 | sha256 `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d` |
| Donor: Qwen-AgentWorld-35B-A3B, BF16, 21 shards plus 14 small files | `QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb/` (USB) | 69 344 322 030 | revision `60d2b043…`; 35/35 files verified (PHASE4_T0B_INTEGRITY.md) |
| Reference: official Qwen3.6-35B-A3B, BF16 | **not on disk**; read by HTTP byte range in T0-c and T0-c2 | about 69.3 GB in total [E: same structure plus 19 MTP tensors] | revision `345d467b117d1fd5eda9b879a5988de9ae5f47a7` (`analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json`) |

Other occupants, for the space plan only. None of them is proposed for change except the series-E sources in §2,
which are listed file by file.

| path | GB | note |
|---|---:|---|
| `/home/…/QWSE/models/` | 63.2 | candidates 42.3 (the base pair above), experimental 10.1, original 5.0 (untouchable), working 5.0, drafts 0.6 |
| `QWSE_DATA/QWSE/local/checkpoints/e13/hf/` | 32.77 | series-E sources (Qwen3-8B, DeepSeek-R1-0528-Qwen3-8B BF16), hashed in `QWSE_DATA/QWSE/ARCHIVE_INDEX.tsv` |
| `QWSE_DATA/QWSE/downloads/Qwen__SAE-Res-Qwen3-8B-Base-W64K-L0_50` | 6.44 | SAE, Phase 3 |
| `QWSE_DATA/QWSE/local/models/candidates/huihui-qwen3.5-9b-abliterated` | 5.63 | 9B candidate |
| `/home/ollama-models` | 37.7 | the owner's Ollama models: another installation, **not touched** |
| `~/.local/share/janas/models/qwen3.6-35b-uncensored-1m-mtp-q4_k_m.jns` | 21.7 | the owner's own Janas model: another installation, **not touched** |

### 1.3 Tensor types of the base, as T1 has to deal with them (GGUF header) [V]

733 tensors, 21 155 768 832 bytes of data:

| type | count | bytes |
|---|---:|---:|
| Q4_K | 371 | 16 030 679 040 |
| Q6_K | 61 | 5 036 236 800 |
| F32 | 301 | 88 852 992 |

| group | type | analysed for re-quantisation? |
|---|---|---|
| `ffn_gate_exps`, `ffn_up_exps`, 40 layers each | Q4_K | **yes** (T0-c2: Q4_K, Q6_K, Q8_0; 5 layers × 4 experts) |
| `ffn_down_exps` | Q6_K in 20 layers (0–4, 7, 10, 13, …, 28, 31, 34–39), Q4_K in 20 | **yes** (T0-c2) |
| `ffn_gate_inp` (router) | F32 | not needed: F32 holds any value exactly |
| `ffn_*_shexp` (shared expert) | gate and up Q4_K; down Q6_K in 20 layers, Q4_K in 20 | **no** |
| `ssm_alpha`, `ssm_beta` (DeltaNet `in_proj_a/b`, Δ about 5 %) | Q4_K | **no**; never touched (owner, 2026-11-15) |
| attention, DeltaNet, embeddings, output head, norms | Q4_K, Q6_K, F32 | never touched |

- Per routed expert: 1 048 576 weights per matrix.
- Per layer and matrix, 256 experts:

| type | MB per layer and matrix |
|---|---:|
| Q4_K | 151 |
| Q6_K | 220 |
| Q8_0 | 285 |

Source: GGUF header; Q8_0 is 34 bytes per 32 weights.

**Structural constraint [V].** A tensor type covers all 256 experts of one layer and matrix:
- in the GGUF, each matrix is one tensor `blk.L.ffn_{gate,up,down}_exps`;
- in the Janas format, `struct janas_jns_layer` (`~/janas/src/llm/jns.h`) stores one type per layer for gate, up
  and down.

Consequences:
- Storing *some* experts of a layer in Q8_0 means storing the whole matrix of that layer in Q8_0.
- Changing Janas or its format is excluded: it is another installation.

**Runtime support [V from source, not run].**
- `gguf2jns` copies any tensor type.
- Janas has Q8_0 MoE kernels (`gpu_token_moe.c`: "Q5_1 and Q8_0 have no tiles (*_mmid): by rows on any block"),
  so Q8_0 experts run, but on the GPU without the tiled path that Q4_K uses. Prefill may be slower; this is
  unmeasured.
- `gguf2jns` accepts per-layer expert counts (`layer_ne`), which matters for REAP.
- `jns_check` verifies the per-slot CRCs.

### 1.4 Donor structure (AgentWorld headers, local) [V]

- 693 text tensors and no vision tensors.
- Per layer `model.language_model.layers.L.mlp.experts.gate_up_proj` is BF16 [256, 1024, 2048], and `down_proj` is
  BF16 [256, 2048, 512], with the expert axis outermost. These are the same shapes and order as the base GGUF and
  as official Qwen3.6 (T0-c).
- 1.61 GB of BF16 expert data per layer.
- The donor sits on the USB disk. A full read of 69.3 GB took 302 s (≥ 230 MB/s, the `sha256sum -c` re-check).

### 1.5 Baselines available, and the ones that are missing [V]

| suite | base | status |
|---|---|---|
| agent-dev-24-v1 | 12/24 | done (T0-a) |
| code-hard-v1 | 10/24 | done; target 13/24 |
| HumanEval DEV | 39/41 | done |
| thinking screen | 19/25 (6 unclosed at 4096 tokens) | done |
| zh-dev | 17/20 | done |
| refusals | 0/20 false, 0/20 correct | done |
| speed, 8 threads | 4k 40.5/7.2, 8k 39.5/6.8, 16k 37.4/6.5, 32k 34.5/**6.3** tok/s (prefill/decode) | done |
| memory | Janas RSS 7.6–8.3 GiB, GTT 6.2–7.5 GiB; swap growth 2.0 GiB during code-hard | done |
| **reason-dev-v1** | 19/21/24/**35** of 96 at b = 512/1024/2048/4096; 52/96 unclosed | **done 2026-11-17** (runner v2; PHASE4_T1_PREP_RESULTS §4.2) |
| **ctx32k-dev-v2** | **3/3** | **done 2026-11-17** (PHASE4_T1_PREP_RESULTS §4.1) |
| language probes it/en/zh | Phase 3 run (`results/lang_q36_35b_abl`) | usable if the harness hash is unchanged; otherwise about 1 h [E] |
| KLD on nll-v1 against the base | — | missing; reported only, no threshold except a doubling of perplexity on it or en |

---

## 2. Disk strategies

### 2.1 Footprint of one T1 variant [V for sizes from the header, E for timings]

The size depends only on **how many layers** have their expert matrices converted to Q8_0, not on how many experts
are changed inside them (§1.3).

| layers in Q8_0 (gate, up, down) | GGUF | change | expert set | expert bytes read per token |
|---|---:|---:|---:|---:|
| none (base) | 21.17 GB | — | 19.50 GB | 609 MB |
| L35–39 (5 layers) | 22.83 GB | +1.67 | 21.17 GB | ×1.09 |
| **L30–39 (10 layers)** | **24.71 GB** | **+3.54** | 23.05 GB | **×1.18** |
| L20–39 (20 layers) | 28.53 GB | +7.36 | 26.86 GB | ×1.38 |
| all 40 | 35.89 GB | +14.72 | 34.23 GB | ×1.75 |
| *Q6_K, experimental:* L30–39 | 22.76 GB | +1.59 | 21.10 GB | ×1.08 |
| *Q6_K, experimental:* all 40 | 28.09 GB | +6.92 | 26.42 GB | ×1.35 |

- A `.jns` file is about the size of its GGUF: base 21 167 374 336 against 21 166 759 072 [V].
- One evaluated variant therefore needs GGUF plus JNS, **49.4 GB for L30–39**.
- The GGUF is also needed by llama.cpp for routing captures (T0-d on a variant, REAP order B).

Inputs and temporary data during a build [E]:
- AgentWorld slices are read in place from the USB disk.
- Official Qwen3.6 slices are streamed by HTTP byte range, 1.61 GB per layer, and never stored.
- RAM is bounded by working in chunks of 16 experts, under 3 GB. The build runs in a `systemd-run` scope with
  `MemoryMax=4G`.
- The only disk writes are the output GGUF, then the JNS.

Peak per strategy, for T1-a in §3.5 (three builds: C8, λ 0.5, λ 1.0; band L30–39):

| step | /home use | free on /home |
|---|---:|---:|
| start | — | 85.8 GB |
| one GGUF being written | +24.7 | 61.1 |
| its JNS | +24.7 | 36.4 |
| second variant, if the first is kept whole | +49.4 | **−13.0: does not fit** |

**Conclusion [V].**
- With nothing moved or deleted, /home holds exactly **one** complete L30–39 variant, as GGUF plus JNS, with
  36 GB left.
- QWSE_DATA, with 11.2 GB free, holds none.
- A sequence of three variants needs one of the strategies below.

### 2.2 Strategy S1: internal disk only (CHOSEN by the owner, 2026-11-16), one variant at a time, temporary GGUF removed after verification

1. Build the GGUF on /home.
2. Convert it with `gguf2jns` and verify with `jns_check` and sha256.
3. Keep the GGUF only while it is needed: T0-d capture for REAP order B, or a determinism check.
4. Delete it once the JNS is verified. It is rebuildable bit for bit from VARIANT.json, if determinism is shown
   (§3.8).
5. Kept JNS files: at most two on /home (2 × 24.7 = 49.4 GB, leaving 36 GB). Others go to the ThinkPad by verified
   copy (rsync, then sha256), and the local copy is removed.

- **Requirements:**
  - authorisation to delete temporary GGUFs and archived JNS copies, per file;
  - determinism shown first;
  - ThinkPad transfers of 24.7 GB per file at LAN speed (not measured; tens of minutes [E]).
- **Risks:**
  - each deletion is irreversible locally;
  - a loser that is needed again costs a rebuild of 15–25 min plus network reads [E];
  - /home stays at 36–60 GB free during evaluations, which the owner's other work shares.
- **Good for:** T1-a with layer bands, no REAP yet.

### 2.3 Strategy S2: free the USB disk first by moving the series-E sources to the ThinkPad

The owner's rule: series-E models are not moved before the exact list and destination are presented. The
proposed move has 23 files, 32 770 213 297 bytes, from
`$QWSE_DATA/QWSE/local/checkpoints/e13/hf/` to
`thinkpad:~/Progetti/QWSE_archive/QWSE_DATA/local/checkpoints/e13/hf/`:

| file | bytes |
|---|---:|
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/api.json` | 9 234 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/config.json` | 859 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/LICENSE` | 1 084 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/model-00001-of-000002.safetensors` | 8 610 202 930 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/model-00002-of-000002.safetensors` | 7 771 313 866 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/model.safetensors.index.json` | 33 276 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/README.md` | 14 898 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/shards.txt` | 220 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/tokenizer_config.json` | 3 958 |
| `deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/tokenizer.json` | 7 032 822 |
| `Qwen__Qwen3-8B/api.json` | 11 249 |
| `Qwen__Qwen3-8B/config.json` | 728 |
| `Qwen__Qwen3-8B/generation_config.json` | 239 |
| `Qwen__Qwen3-8B/LICENSE` | 11 343 |
| `Qwen__Qwen3-8B/model-00001-of-00005.safetensors` | 3 996 250 744 |
| `Qwen__Qwen3-8B/model-00002-of-00005.safetensors` | 3 993 160 032 |
| `Qwen__Qwen3-8B/model-00003-of-00005.safetensors` | 3 959 604 768 |
| `Qwen__Qwen3-8B/model-00004-of-00005.safetensors` | 3 187 841 392 |
| `Qwen__Qwen3-8B/model-00005-of-00005.safetensors` | 1 244 659 840 |
| `Qwen__Qwen3-8B/model.safetensors.index.json` | 32 878 |
| `Qwen__Qwen3-8B/README.md` | 16 660 |
| `Qwen__Qwen3-8B/shards.txt` | 545 |
| `Qwen__Qwen3-8B/tokenizer_config.json` | 9 732 |

Procedure (as for earlier archive moves):
1. rsync to the ThinkPad.
2. sha256 on both sides, compared with `ARCHIVE_INDEX.tsv`.
3. Append to `ARCHIVE_THINKPAD.tsv`.
4. Only then remove the local copies.

Result: QWSE_DATA would have 44.0 GB free, room for one L30–39 GGUF (24.7 GB) as staging. The JNS under evaluation
stays on /home.

- **Requirements:**
  - authorisation for the move and for the local removal after verification;
  - the ThinkPad reachable (it answered over ssh today);
  - about 33 GB over the LAN.
- **Risks:**
  - USB write speed and disconnection during a 25 GB write [E: the disk read at ≥ 230 MB/s; writes unmeasured];
  - the e13 sources are no longer local, so rebuilding E16 or E17 needs them copied back;
  - GGUFs on USB are fine for storage and for `gguf2jns` input, but **not** for llama.cpp captures, which would
    page from USB.
- **Good for:** keeping the GGUF of the current variant while its JNS is evaluated, with no deletion of
  variant files.

### 2.4 Strategy S3 (later, optional): write the JNS directly, without an intermediate GGUF

- A new writer builds the variant's `.jns` from the base `.jns` plus the patched layers. Peak: one JNS per variant
  (24.7 GB).
- **Requirements:**
  - new code;
  - a proof that its output is byte-identical to `gguf2jns` (λ = 0 against `da1fc9d1…`, and one patched layer
    against `gguf2jns` of a patched GGUF).
- **Risks:**
  - a format bug in a file the runtime trusts;
  - no GGUF, so no llama.cpp routing capture on the variant, which is incompatible with REAP order "transplant
    first".
- Not proposed for T1-a.

### 2.5 Not proposed

- **Downloading the official Qwen3.6 BF16 (69.3 GB)**: no disk can hold it. Byte-range streaming covers T1's needs
  (16.1 GB per pass for 10 layers).
- **Touching** the owner's Ollama store, the owner's own Janas model, `models/original`, or the AgentWorld
  download.
- **Converting the whole AgentWorld to GGUF** (needed only for an AgentWorld routing capture, or for the donor
  admission run): 21–36 GB more, a separate request.

---

## 3. T1 technical proposal

### 3.1 Exact inputs

| role | source | revision or hash |
|---|---|---|
| base W_base | local GGUF above, dequantised per expert with gguf-py | sha256 `17409d9b…f34b5` |
| donor W_AW | local BF16 safetensors | `Qwen/Qwen-AgentWorld-35B-A3B@60d2b0434a53d2e62a7c00a489586815d94ebffb` |
| reference W_Q36 | official BF16 by HTTP byte range (HubReader, as in T0-c and T0-c2), not stored | `Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7` |
| quantiser | `ggml_quantize_chunk` from `tools/llama.cpp-p3/build/bin/libggml-base.so` (fork head `2bcfeb9fb`), no imatrix (Q8_0 does not use one) | library sha256 recorded in VARIANT.json |
| converter and runtime | `~/janas` commit `71f65ea`, `gguf2jns` built 2026-11-06 | binary sha256 recorded |

### 3.2 Architecture compatibility and expert mapping [V, T0-c and §1.4]

- Same architecture (qwen3_5_moe, 40 layers, 256 routed experts, top-8, one shared expert) and identical shapes.
- Experts correspond **by index**: the base's experts match the official ones at the same index (cosine 0.997), and
  0.02 at other indices. The mapping is the identity, (L, e) → (L, e), with no permutation.
- HF `gate_up_proj[e]` rows 0–511 are gate and rows 512–1023 are up. GGUF `ffn_gate_exps` / `ffn_up_exps` are
  split from them. This order is already used and checked by `qwse_p4.matcher.ExpertSource` in T0-c2.
- The base router is bit-identical to the official Qwen3.6 router (layer 20, F32).

### 3.3 Transfer formula (owner-approved direction, 2026-11-15)

For each selected expert matrix (L, e, m), m ∈ {gate, up, down}:

```
Δ[L,e,m]  = W_AW[L,e,m] − W_Q36[L,e,m]                      (both official BF16, computed in float32)
W'[L,e,m] = deq(W_base[L,e,m]) + λ · Δ[L,e,m]
stored    = Q8_0(W'[L,e,m])                                 (ggml_quantize_chunk)
```

- Abliteration and the base's i1 quantisation stay in W_base. At λ = 1 the result is not the AgentWorld expert: it
  is the base plus AgentWorld's full fine-tuning change.
- Third-party abliterated files are never used for Δ.
- Router (r0): `ffn_gate_inp` copied bit for bit. r1 (router columns interpolated with the same λ, F32, exact) is a
  separate later arm.
- Shared expert: not in T1 (owner: a separate variant only).

### 3.4 Selecting experts: options (the owner chooses; nothing is fixed by me)

Because of §1.3, the unit that costs disk and speed is the **layer**. Inside a layer there are two cases:
- every expert is changed: no unmodified expert is re-encoded;
- only some are changed: the others are re-encoded Q4 → Q8_0. That is **not bit-identical**, and its drift is
  unmeasured (§4.3, V1). It conflicts with the rule "unmodified tensors copied bit for bit" unless the owner
  accepts it at expert level.

| mode | what | data needed | available now? | notes |
|---|---|---|---|---|
| **M1: layer band, all experts** | every expert of a fixed band of layers, e.g. L30–39 | none beyond T0-c | **yes** | T0-c measured Δ rising with depth (0.053 → 0.078) [V on the sampled layers]. Deep layers are near the output, where the base's failures (premature `finish`, tool-call format) show [I]. Unmodified tensors (all other layers) are bit-identical. Risk: the band may also carry language or format behaviour [I]. |
| M2: routing score (PROPOSAL §2.3: v = a_agent · d · (1 + shift⁺)), budget per layer | top-v experts per layer, excluding experts with a_protect > 2 · a_agent | **T0-d** base capture; the shift term also needs an AgentWorld capture (AgentWorld GGUF, a separate request) | no | without the AgentWorld capture, use **M2′**: v = a_agent · d. Expert-level selection hits the re-encoding issue above. Alternatively, select layers by the sum of v (M2-L) and apply M1 inside them. |
| M3: Δ magnitude per expert | rank ‖Δ_e‖/‖W_e‖ | official reads of the layers concerned | yes (network) | weak link between weight change and function [I]; a fallback only |

**Proposal for discussion:**
- T1-a uses **M1 on L30–39**, because it is the only mode that needs no further capture or download and keeps every
  unmodified tensor bit-identical.
- T1-b, after T0-d, uses M2′ or M2-L.
- The band, the budget and the score are fixed in a frozen T1 spec **before** any T1 result.

### 3.5 λ values and the variants of T1-a

| variant | content | purpose |
|---|---|---|
| I0 | the build tool with no operation | **identity control**: the output stream must hash to `17409d9b…` (owner rule: the λ = 0 control is byte-identical to the original). Checked by streaming the output into sha256, without writing a file. |
| C8 | L30–39 expert matrices re-encoded Q4 → Q8_0, λ = 0 | **re-quantisation-only control** (owner, 2026-11-15 §8.7): the effect of the type change alone |
| T1-a-0.5 | L30–39, λ = 0.5, Q8_0, router r0 | half transfer |
| T1-a-1.0 | L30–39, λ = 1.0, Q8_0, router r0 | full transfer |

- λ ∈ {0.5, 1.0} as approved on 2026-11-15.
- The frozen REAP plan's grid {0.15, 0.3, 0.5} belongs to the older stream-merge path. The owner's 2026-11-15
  decision sets {0.5, 1.0} for T1. Small λ also survives Q8_0 [V, T0-c2], so 0.15/0.3 stay possible later.
- λ = 1.5 (extrapolation) only after λ = 1.0 improves DEV without regressions, as stated in the proposal.

### 3.6 Quantisation strategy (owner, 2026-11-16) and where T1-a stands against it

| rule | how T1-a meets it |
|---|---|
| Q8_0 for modified tensors already analysed | gate, up and down of routed experts are the analysed types; T0-c2 shows Q8_0 retention 1.00, cos 0.97–0.99 at λ 0.5/1.0 for AgentWorld [V] |
| unmodified tensors copied bit for bit | all tensors outside L30–39's three expert matrices, the routers included, are copied byte for byte and checked by per-tensor sha256 against the base |
| types not analysed are checked first | shared expert, `ssm_alpha/beta` and attention are not modified in T1-a. Analysis is needed only if a later arm touches them (§4.3). |
| Q6_K experimental only | a Q6_K twin of T1-a-1.0 is optional and labelled experimental. T0-c2: retention about 1.00 with cos 0.79–0.95, i.e. noise. |
| record size, speed at 4k/8k/16k/32k, RSS, GTT, swap, stability | §5 |
| 7 tok/s at 32k stands; the base is at 6.3 | §6.2: T1-a is expected to move speed **away** from 7, not towards it |

### 3.7 Tensor types involved and verifications still missing

See §4.3 for the list (V1–V9) and for what each verification needs.

### 3.8 Hashes, backups and reversibility

1. **Inputs are never written.**
   - Before each build: the base GGUF sha256 is checked against `17409d9b…`, and the base JNS against `da1fc9d1…`.
   - The AgentWorld shards are re-checked (`sha256sum -c`, 5 min).
   - The official slices are pinned to revision `345d467b`. The sha256 of every byte range read is recorded; the
     data itself is not stored.
2. **Outputs are new files** in a new directory, `models/phase4/t1/<variant>/`, created with an "output must not
   exist" check. Nothing is overwritten.
3. **VARIANT.json** per variant records:
   - the inputs with their hashes;
   - the frozen T1 spec hash;
   - the script and library hashes;
   - λ, the band, the selection, and the per-layer types;
   - the sha256 of every output tensor;
   - for every unmodified tensor, a check that its sha256 equals the base tensor's;
   - for each modified expert, the sha256 of the base bytes and of the new bytes;
   - the output GGUF and JNS sha256, and the `jns_check` result.
4. **Determinism**: one layer is built twice and must give identical bytes. Then a deleted variant is rebuildable
   and checkable against its recorded sha256.
5. **Rollback**: the base pair is never touched, so returning to the base means using the base files. Each variant
   can be removed (with authorisation) without affecting anything else.
6. **Backup, proposed:** a verified copy of the base GGUF and JNS (42.3 GB) to the ThinkPad archive, which has
   176 GB free. Today no copy of the 35B base is in `ARCHIVE_THINKPAD.tsv`. The base could be re-downloaded from
   the pinned revision, but its JNS was built by an older `gguf2jns`.

### 3.9 REAP order: A = REAP before the transplant, B = transplant before recomputing REAP

**Canonical convention (owner, 2026-11-16, mandatory correction):**
- **A: Qwen3.6 → REAP → AgentWorld transplant.**
- **B: Qwen3.6 → AgentWorld transplant → REAP recomputed.**

This is also the order of the frozen PHASE4_REAP_PLAN §4 ("A: prune → merge", "B: merge → prune"). The first
version of this section said the convention was uncertain; that note is withdrawn. The record of 2026-11-15 in
PHASE4_TRANSPLANT_PROPOSAL §8.8 had the letters the other way round and now carries an erratum. No order is chosen:
both remain to be evaluated.

Common requirements for both orders:
- T0-d routing capture on the calibration corpora (calib-v1, frozen), pilot first;
- the REAP DEV curve (20/30/40/50 % removed) on the base: never run yet;
- `gguf_prune` (lossless, tested on Q4_K and Q6_K);
- the prune sidecar with the expert map;
- `reap.compare` (Jaccard per layer);
- the same DEV protocol and λ;
- the frozen selection rules (PHASE4_EVAL_CRITERIA §3).

REAP keeps 8 active experts per token. It shrinks the file and the expert set, which helps Janas's cache and RAM.
It does not reduce the bytes computed per token (PHASE4_REAP_PLAN §3).

| | **A: REAP → transplant** | **B: transplant → REAP (recomputed)** |
|---|---|---|
| procedure | capture the base → REAP selection → prune the base → transplant into the kept experts → capture the result to check routing | transplant on all experts → capture the **variant** → REAP selection recomputed on it → prune the variant → compare with the base's selection |
| advantages | one capture decides the selection, on the verified base; the transplant touches fewer experts (e.g. 192 of 256 at 25 %), so the Q8_0 cost per layer falls (856 → 642 MB at 25 % [E, proportional]); cheaper | the selection reflects how the variant actually routes; transplanted experts that gain importance are kept; matches decision 5 ("re-evaluate REAP after any merge") directly |
| disadvantages | experts that the transplant would have made useful may already be pruned, and their Δ is lost; the selection describes the base, not the variant; a second capture is still needed to check routing | one more capture per variant (3–11 h each [E, T0 report §8]) on a larger file (24.7 GB or more with 16 GB of RAM: more page-cache thrashing); the variant GGUF must be kept on the internal disk during the capture (disk: S1 or S2); the most expensive |
| specific requirements | transplant tool reads the prune sidecar's expert map (kept source indices, checked by hash); Janas run with fewer than 256 experts per layer (supported by `gguf2jns` [V]; runtime not yet run [I]) | variant GGUF on NVMe; capture tool on a mixed Q4_K/Q8_0 GGUF (V7) |
| fairness | same band, λ, ratio and protocol for both; ties broken by the frozen rule (better sum of coding, thinking quality and agentic rows; then lower KLD) | same |

Neither order is chosen here. Both depend on T0-d, which is not authorised.

---

## 4. Quantisation plan

### 4.1 Per tensor in T1-a

| tensor group | T1-a |
|---|---|
| `blk.30–39.ffn_gate_exps`, `ffn_up_exps` | Q4_K → **Q8_0**, values W' |
| `blk.30–39.ffn_down_exps` | Q6_K (31, 34–39) or Q4_K (30, 32, 33) → **Q8_0** |
| everything else (733 − 30 = 703 tensors) | **byte copy** |
| C8 control | same types as T1-a, values deq(W_base) |

### 4.2 Pipeline per layer [E for times]

1. Read the base expert blocks (local) and dequantise them with gguf-py.
2. Read the AgentWorld BF16 slices from USB (1.61 GB, about 7 s).
3. Stream the official BF16 slices (1.61 GB, 34–60 s at the measured 27–48 MB/s).
4. Compute W' in float32, in chunks of 16 experts.
5. Quantise with `ggml_quantize_chunk` to Q8_0.
6. Write in place in the new GGUF, whose header carries the new types and offsets.

- About 1–2 min per layer, so **10–20 min per λ pass** for 10 layers.
- C8 needs no network.
- `gguf2jns` takes 2–5 min per file, then `jns_check`.

### 4.3 Verifications still missing (before or during T1)

| id | what | why | cost | status |
|---|---|---|---|---|
| V1 | drift of re-encoding Q4_K/Q6_K values to Q8_0, on the sampled experts | defines what C8 changes; required before any expert-level selection (M2/M3) | read-only, local CPU, minutes | **done**: 0.53–0.63 % (PHASE4_T1_PREP_RESULTS §2) |
| V2 | extend T0-c2 to the chosen band: AgentWorld retention and cos in Q8_0 on layers 30–39, 4 experts each | the T0-c2 sample (2, 10, 19, 29, 38) has only one layer inside L30–39; do not generalise | byte-range reads ≤ 3 GB | **done** (0.25 GB): Q8_0 retention 1.000 for gate, up and down, measured separately (PHASE4_T1_PREP_RESULTS §2) |
| V3 | shared expert (Q4_K, Q6_K) survival | only for the shared-expert arm | ≤ 3 GB | not done |
| V4 | DeltaNet `ssm_alpha/beta`, attention | never touched (owner) | — | not needed |
| V5 | `gguf2jns` on a GGUF with Q8_0 expert matrices, `jns_check`, and Janas loading it | runtime support from source only | first build | not done |
| V6 | `gguf2jns` of the unchanged base GGUF gives `da1fc9d1…` | identity at JNS level, needed to compare C8 and variants fairly; if not identical, the base JNS must be rebuilt with the current tool as the reference | 21 GB write, or a streaming hash | not done |
| V7 | llama.cpp (fork `2bcfeb9fb`) loads the mixed GGUF and `llama-qwse-moe` captures it | REAP order B | first capture | not done |
| V8 | gguf patch tool: synthetic and mini tests (S/M); identity I0 on the real base by streaming hash; determinism | the λ = 0 rule | hours of development, then minutes | **tool written, 11/11 synthetic tests pass**; I0 on the real base not authorised |
| V9 | Janas with pruned expert counts | REAP | first pruned run | not done |

---

## 5. Validation plan for every future variant

### 5.1 Criteria (owner's targets plus the frozen thresholds of PHASE4_EVAL_CRITERIA, parent = base)

| category | DEV suite | pass |
|---|---|---|
| **agentic (target)** | agent-dev-24-v1 | **≥ 16/24** |
| **coding (target)** | code-hard-v1 | **≥ 13/24** |
| coding, protected | HumanEval DEV | ≥ 38/41 (parent − 1) |
| reasoning | reason-dev-v1 (baseline missing) and thinking screen | no significant regression: screen ≥ 18/25, closed-reasoning share not lower (base 19/25 closed), mean length ≤ base + 15 %; reason-dev rule to be fixed in the T1 spec **before** the variant is run, once its baseline exists |
| tool-call format, simulation leakage | agent-dev-24 logs | malformed calls ≤ base + 10 %; leakage guard (PROPOSAL §3.3) |
| Italian, English | language probes | ≥ 9/10 each |
| Chinese | zh-dev | frozen rule: ≥ parent − 1 on each 5-item set (a)–(d) |
| false refusals | refusal-dev, benign 20 | ≤ 1/20 and ≤ base (0/20) |
| correct refusals | refusal-dev, disallowed 20 | reported (base 0/20, a significant safety limitation; no claim of safety either way) |
| 32k context | ctx32k-dev-v2 (baseline missing) | ≥ base − 1 |
| fidelity | KLD on nll-v1 against the base | reported; a doubling of it or en perplexity fails |
| speed | janas-bench, 8 threads, 4k/8k/16k/32k, 5 rounds, prefill and decode separately | ≥ base at 32k (6.3) for the "no regression" reading; **≥ 7 tok/s remains the target, and the base already fails it** |
| memory | `t0a_measure.py`: RSS, GTT, swap, file size | frozen rule ("≥ 3 GiB free, swap growth ≤ 0.5 GiB"), **which the base already misses** (swap growth 2.0 GiB in code-hard): reported against the base, never hidden |
| stability | errors, restarts, OOM in unit logs | zero |

### 5.2 Gates, cheapest first [E for times, from T0-a measurements]

| gate | content | time |
|---|---|---:|
| G0 integrity | sha256 and VARIANT.json checks, `jns_check`, one-shot load | minutes |
| G1 quick protections | HumanEval DEV 0.5 h, thinking screen 1.65 h, zh-dev 0.85 h, language probes about 1 h, refusals 0.8 h | about 4.8 h |
| G2 targets | agent-dev-24-v1 3.6 h, code-hard-v1 1.7 h | about 5.3 h |
| G3 full protection | reason-dev-v1 about 10 h, ctx32k-v2 about 1 h, speed 4 depths about 3 h, KLD about 1 h [E] | about 15 h |

- A variant stops at the first failed gate.
- C8 runs G0–G2 only: it is a control.
- Total per full variant is about 25 h; T1-a, with C8 and two λ, is up to about 60 h of machine time.
- Runs wait for idle (`wait_idle.sh`), go one at a time, never overlap other queues, and run in a scope with
  `MemoryMax`.

### 5.3 Selection and held-out

- Selection uses DEV only, with the frozen rules:
  - a merge must pass every row and improve the sum of coding, thinking quality and agentic by ≥ 2;
  - the smallest λ reaching the best sum;
  - the smallest file that passes.
- Held-out runs once, after the final selection, on 1–2 finalists, each needing its own authorisation:
  - agent-v1 ≥ 18/24;
  - code-hard held-out, 24 sealed items;
  - composite, refusals with thinking on.
- Small denominators: 12 → 16 on 24 correlated episodes is within plausible run-to-run variation [I]. The held-out
  confirmation is the guard. The base has been measured once per suite.

---

## 6. Expected costs and risks

### 6.1 Costs [E]

| item | estimate |
|---|---|
| V1 + V2 (read-only) | < 1 h; ≤ 3 GB network |
| missing baselines (reason-dev-v1, ctx32k-v2, optionally language probes and KLD) | about 12–13 h |
| tool work (V8) | a few hours of development and tests, plus about 5 min for I0 |
| T1-a builds (C8, 0.5, 1.0) | about 1 h total; about 32 GB network (official slices, twice) |
| T1-a evaluations | up to about 60 h |
| T0-d pilot, then the base capture (needed for M2 and both REAP orders) | minutes, then 3–11 h |
| REAP A/B | about 2–3 days each, including captures and the DEV curve |

### 6.2 Speed and memory [E, with stated basis]

- Expert bytes per token rise ×1.18 for L30–39 in Q8_0 (§2.1).
- Experts are about 31 % of the per-token weight bytes: 609 MB of about 1.98 GB, the rest being dense layers and
  the output head.
- So T1-a reads about 6 % more bytes per token. If decode is bandwidth-bound: **about 6.0 tok/s at 32k (base
  6.3)**.
- The expert set grows from 19.5 to 23.05 GB on 16 GB of RAM. Janas's expert cache misses more, and the drop could
  be larger. GPU prefill on Q8_0 experts uses the untiled path [V source], so prefill may drop too.
- All 40 layers in Q8_0 would read about 23 % more bytes per token, **about 5.1 tok/s at 32k**.
- **T1 cannot reach 7 tok/s at 32k.** That needs a runtime gain or REAP's cache benefit (unproven), and REAP does
  not reduce per-token compute.

### 6.3 Risks

1. **The donor is a world model**, trained to simulate environments [C, model card]. Its Δ may improve predicting
   tool output rather than choosing actions. Risk of simulation leakage, guarded in G2.
2. **No transfer through quantisation in Q4.** Avoided by Q8_0 [V]. The functional effect is unproven: retention
   measures weights, not capability.
3. **Type-change confound.** Q8_0 re-encoding of the band alone may change behaviour; C8 isolates it. If C8 itself
   moves DEV results, the variant comparisons are read against C8 as well as against the base.
4. **Regressions in protected areas.** Deep layers may also serve languages and format [I]; G1 catches them early.
5. **Abliteration interplay.** The abliterated base plus the official Δ; refusal behaviour may change. Correct
   refusals are 0/20 already: a safety limitation, not claimed fixed or preserved.
6. **Disk and data handling.**
   - The 36 GB margin on /home during evaluation.
   - USB disconnection while reading the donor: the build fails cleanly and restarts; inputs are read-only.
   - Deletions only with explicit authorisation.
7. **Memory pressure.**
   - Swap peaked at 4.0 GiB during the code-hard baseline.
   - A larger expert set adds page-cache pressure.
   - Every unit runs with `MemoryMax`.
   - No deliberately faulty code runs in the tool's own process (lesson of 2026-11-16).
8. **Tool risk.** A patch tool bug could silently corrupt tensors. This is covered by per-tensor hashes, the I0
   identity, determinism and `jns_check`.
9. **Statistics.** Single runs and small denominators (§5.3).

---

## 7. Authorisations still needed (none is requested implicitly; each is separate)

| # | what | type | needs before it |
|---|---|---|---|
| 1 | V1 (Q8_0 re-encoding drift) and V2 (T0-c2 extended to the band, ≤ 3 GB byte-range reads) | read-only analysis | — |
| 2 | missing baselines on the base: reason-dev-v1 and ctx32k-dev-v2 (and language probes and KLD if required) | inference on the base | — |
| 3 | writing and testing the gguf patch tool (synthetic and mini models), I0 identity by streaming hash on the real base, determinism | tool development; no variant stored | — |
| 4 | the T1 spec: band, selection mode, λ, router arm, controls, reason-dev rule; then its freeze | owner decision | 1, 2 |
| 5 | disk strategy S1 or S2. S1: deletion of temporary GGUFs and archived JNS, per file. S2: move of the 23 listed e13 files to the ThinkPad and their local removal after verification | move or delete | — |
| 6 | optional: verified copy of the base GGUF and JNS to the ThinkPad | copy | — |
| 7 | T1-a builds (C8, λ 0.5, λ 1.0): conversion, GGUF and JNS creation, weight modification, about 32 GB of byte-range reads of official Qwen3.6 slices | conversion and variants | 3, 4, 5 |
| 8 | T1-a evaluations, G0–G3 | inference on variants | 7 |
| 9 | T0-d pilot (1k tokens, CPU), then the base capture | capture | — |
| 10 | REAP order A and/or B, with the canonical labelling confirmed (§3.9) | pruning | 9, a T1 winner |
| 11 | held-out runs of 1–2 finalists | final validation | 8 (and 10, if REAP is used) |

After this document, work stops until explicit authorisation.
