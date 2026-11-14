# Rebuilding E16 from scratch

E16 is for personal use only and is not distributed (NVIDIA Open Model License; see `analysis/licenses/LICENSES.md`).
The donor's weights were moved off this machine on 2026-11-14 to free 16 GB (kept in the owner's private archive,
not published). This file records everything needed to rebuild E16 byte for byte from the public checkpoints.

## Result

- File: `models/experimental/e16_nemotron_lam0.15/model.gguf` (kept).
- sha256: `931ca6faabaa89ddaad4d8eac17f03b91cc13d48a8a1d88aa9a52e5f2623b919`, 5 027 779 616 bytes.
- Formula: W = P(I + λ(D − I)), λ = 0.15, P = I − r rᵀ (abliteration), one Q4_K_M quantisation with an importance
  matrix and E16's per-tensor types.

## Inputs

| input | where | identity |
|---|---|---|
| I = Qwen3-8B | `checkpoints/e13/hf/Qwen__Qwen3-8B` (kept) | `Qwen/Qwen3-8B@b968826d9c46dd6066d109eabc6255188de91218` |
| D = Nemotron-Cascade-8B | deleted; download again | `nvidia/Nemotron-Cascade-8B@276a779fe0c1fe2d63a68fd573fec7b4b0a1907e` |
| abliteration direction r | `analysis/tensors/ffn_down_common_null_direction.npy` (kept) | sha256 `7bdd21cdee09b3bfebc773c48cd52380f329fb04bbcd886779fad470b5de7238` |
| importance matrix | `checkpoints/imatrix_e13/orig_mix.gguf` (kept) | sha256 `9eecaf83ddb61ba810a35999cc079d4baafeb83ebf53955e5c3c1d9a02961b7f` |
| quantiser | `tools/llama.cpp` (branch `qwse-p2`) | commit `d18ef2556cbba9dfd90e8d19f39941e9b82cc1bd` |
| builder | `scripts/make_e13_donor.py` | sha256 at the time of this note: `d57ba30d4483e6fd39ff1dd71cb8d485d1668ef41583cbbd5cfbc719ef7f8450` |

Donor shards (Hub LFS sha256):

| file | bytes | sha256 |
|---|---:|---|
| model-00001-of-00004.safetensors | 4932755120 | a79d0d910148f8374f8f0a76e01c5486c8da83dfda3998e03058209593446e6d |
| model-00002-of-00004.safetensors | 4986093648 | e8795e361de53fd4b10488180907c0ba4552f6e987585917c159376d2c41b429 |
| model-00003-of-00004.safetensors | 4994579136 | b9ca57ff03c310b94bef764e3d11911abc56353ab1accc6f651d0d47df810f36 |
| model-00004-of-00004.safetensors | 1468088904 | 996be179b23802df3366adf2a47c174d024c80b8c03786e64880244ed77b6343 |

The donor's metadata (Hub listing, config, index, model card, tokenizer config) is kept in
`analysis/donors/raw/nemotron-cascade-8b-metadata/`.

## Commands

```bash
cd ~/Progetti/QWSE && source scripts/env.sh
QWSE_HF_DIR=$PWD/checkpoints/e13/hf scripts/fetch_hf_checkpoint.sh nvidia/Nemotron-Cascade-8B 276a779fe0c1fe2d63a68fd573fec7b4b0a1907e
python scripts/make_e13_donor.py --donor nvidia__Nemotron-Cascade-8B --lam 0.15 \
    --imatrix checkpoints/imatrix_e13/orig_mix.gguf --name e16_rebuild
sha256sum models/experimental/e16_rebuild/model.gguf   # must equal 931ca6fa...b919
```

`fetch_hf_checkpoint.sh` checks every shard against the sha256 above. Run time is about 40 minutes on this laptop,
with 16 GB of free disk for the download plus 16 GB for the F16 intermediate.

## Rebuild check before deletion

See the end of this file. The donor was moved only after a rebuild with the current scripts gave the same sha256.

- 2026-11-14 18:31:21: rebuilt with the current scripts, sha256 931ca6faabaa89ddaad4d8eac17f03b91cc13d48a8a1d88aa9a52e5f2623b919, identical to E16. Donor moved to the ThinkPad archive.
