# Phase 4 T0-b: Qwen-AgentWorld-35B-A3B download integrity report

Date: 2026-11-16. Authorised by the owner on 2026-11-16 (BF16 download plus integrity verification only).
Not authorised and not done: weight conversion (Q8_0/Q4_K_M/Q6_K), variants, transplant, REAP, T1, deletion of
temporary files.

## Source

| Field | Value |
|---|---|
| Repository | `Qwen/Qwen-AgentWorld-35B-A3B` |
| Revision (pinned) | `60d2b0434a53d2e62a7c00a489586815d94ebffb` |
| Declared size | 69 344 322 030 bytes (35 files) |
| Licence | Apache-2.0 (README front matter `license: apache-2.0`; `LICENSE` file is the Apache 2.0 text) [V] |
| Architecture (config.json) | `Qwen3_5MoeForConditionalGeneration`, `model_type: qwen3_5_moe` [V] |
| Destination | external SSD `QWSE_DATA` (ext4), `QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/<revision>/` |

## Procedure

- `scripts/download_agentworld.sh`: every file was downloaded from the pinned revision with `curl -C -` to
  `<file>.part` in the destination folder, then verified, then renamed on the same filesystem. There was no second
  full copy and no temporary file elsewhere.
- Expected hashes come from the Hub tree metadata recorded before the download
  (`analysis/phase4/t0b_agentworld_files.json`): LFS SHA-256 for the 21 shards and `tokenizer.json`, git blob SHA-1
  for the 13 small files.
- systemd unit `qwse-p4dlaw` with MemoryMax 2G: 55 min 47 s wall clock, 7 min 13 s CPU, peak memory 2 GB.
  The download finished at 2026-11-16 16:34:56.
- Independent re-check after the download: plain `sha256sum -c` of the 22 LFS files against a list rebuilt from the
  Hub metadata, not from the downloader's own output. Result: 22/22 OK, 5 min 2 s.
- `model.safetensors.index.json` maps 693 tensors to 21 shards. Every shard is present. Its `total_size` is
  69 321 221 376 bytes of tensor data.

## Result

- **35/35 files ok, 0 failures, 69 344 322 030 bytes on disk**, equal to the declared size [V].
- No `.part` file is left. No other model, installation or checkpoint was moved, deleted or modified.
- Free space on `QWSE_DATA` after the download: 11 221 970 944 bytes (about 11.2 GB). This is not enough for a full
  BF16 → GGUF conversion on the same disk. Any conversion needs its own plan and authorisation.

| Record | SHA-256 |
|---|---|
| `analysis/phase4/t0b_agentworld_integrity.json` (per-file results) | `e7f0875aed2146a138451260863ebd063f8020bf609def0ccdf1978693da1ba5` |
| `analysis/phase4/t0b_agentworld_files.json` (expected metadata) | `570a8a9262a6c9a183e023e76900034b25655b6269bea3b26d85818c0d9b9110` |
| `scripts/download_agentworld.sh` | `84c6969f03ec4a1491529bfb7d69c92424c35c5c4f62b880ec06966b8e78cda4` |

## Per-file sizes and hashes

| File | Bytes | Hash kind | Hash | Status |
|---|---:|---|---|---|
| `.gitattributes` | 1 570 | git blob sha1 | `52373fe24473b1aa44333d318f578ae6bf04b49b` | ok |
| `LICENSE` | 11 343 | git blob sha1 | `1d5180a42f1c3383ba7c7bd0a50f0837ef0168df` | ok |
| `README.md` | 11 190 | git blob sha1 | `555ae113ee2d1c1267571a2148e2f7abd29ffd54` | ok |
| `chat_template.jinja` | 8 051 | git blob sha1 | `15cd48f189fa612773a48a010b61d14111be7ee0` | ok |
| `config.json` | 3 583 | git blob sha1 | `290abdcf1c5b0312882b03accd4783d2db2f2f16` | ok |
| `configuration.json` | 48 | git blob sha1 | `f9291c34499303a5103dea21c45e605bb20981bb` | ok |
| `generation_config.json` | 202 | git blob sha1 | `2100d4138dbe02c8e329a7e1c48e54e6d5c427a7` | ok |
| `merges.txt` | 3 353 259 | git blob sha1 | `a494e019ca1502219fd0128658b979e5f05ae8e8` | ok |
| `model-00001-of-00021.safetensors` | 3 221 427 536 | sha256 (LFS) | `87e3b0dd296f3d0e723b72e58474bc61d613a4428dce91025234a68770c7308b` | ok |
| `model-00002-of-00021.safetensors` | 3 258 975 384 | sha256 (LFS) | `e3d857f4d5ce2df35b7f1db4d0376aed7d08e0ca0c66e74f9a59fe94a4ec43c7` | ok |
| `model-00003-of-00021.safetensors` | 3 221 226 048 | sha256 (LFS) | `094da1e16b80fc3a3ea69272a399f5ce8f589fa133cf8eb7da07be7e9ebe96e9` | ok |
| `model-00004-of-00021.safetensors` | 3 263 173 992 | sha256 (LFS) | `b4b35aa2a06f25d1999584554c93939b7153f5e3bd742020a8c8577f292bf3f5` | ok |
| `model-00005-of-00021.safetensors` | 3 271 755 384 | sha256 (LFS) | `e404f494eed7dba0cc17275c2a78f6bebac892fea9e36b3ca4bf0ef6f6bacaa5` | ok |
| `model-00006-of-00021.safetensors` | 3 221 226 048 | sha256 (LFS) | `df8e50cc4b39e20b6a9230f74dccd5983a5ea122ec034ea64681781f010b5058` | ok |
| `model-00007-of-00021.safetensors` | 3 222 340 416 | sha256 (LFS) | `ea1106a42dc1ad5ef8eca0368b8554b9baa2f80382ffdbe3bcb2b37c76e251ce` | ok |
| `model-00008-of-00021.safetensors` | 3 221 230 464 | sha256 (LFS) | `a55da43e6b0a7b4e6cb694a99e5771f41bd7ccfe2ab17fdbb4ce61ac720f78b0` | ok |
| `model-00009-of-00021.safetensors` | 3 256 877 912 | sha256 (LFS) | `40d11673e7439f6bb40323daf220b2bca0d5234ed1b61f796e0ab3ffd1193bfe` | ok |
| `model-00010-of-00021.safetensors` | 3 363 838 800 | sha256 (LFS) | `8fef1c12dfed720dc8e7842a872a678393e3289cc68a49183766bd22ae70acb0` | ok |
| `model-00011-of-00021.safetensors` | 3 784 847 976 | sha256 (LFS) | `e3eb8dc24da411913a950a4191d513f9ae8a70a26b1c0488b887cc8a59b2f603` | ok |
| `model-00012-of-00021.safetensors` | 3 221 230 280 | sha256 (LFS) | `b60240c4d2f5a3cc489b4c4f197bff4cbb56b1b38bc139b57f78cdaa20e62ba5` | ok |
| `model-00013-of-00021.safetensors` | 3 259 172 088 | sha256 (LFS) | `8ee5d6246bb4996157944090ee0b940e29769998cda46d86d3b7c70cb664228c` | ok |
| `model-00014-of-00021.safetensors` | 3 222 278 984 | sha256 (LFS) | `3132403084227cf9b40aa1fc238d4cb8e820bb1516524683a87fe14f6ffa2b88` | ok |
| `model-00015-of-00021.safetensors` | 3 254 780 624 | sha256 (LFS) | `02a8a1c0978a4ad942bb9b08d373b87818a051d725c5f3986376a15c48bda681` | ok |
| `model-00016-of-00021.safetensors` | 3 223 389 016 | sha256 (LFS) | `4fc007b8c939ff8a5d1a17fefa80f8ec093889f22ab08484311cc87391557631` | ok |
| `model-00017-of-00021.safetensors` | 3 254 784 856 | sha256 (LFS) | `633b3eefe26ddb3d7b65d4e07883da8cb11e8579e4602e21a8ca6b5e8dc0926c` | ok |
| `model-00018-of-00021.safetensors` | 3 242 394 864 | sha256 (LFS) | `732b4f76adf16c1bfc47b16b8df39c81bb241d0ccd214e6a5bd14f7ea42570c8` | ok |
| `model-00019-of-00021.safetensors` | 3 221 226 048 | sha256 (LFS) | `bf1c8f06059a0dc4c4cd60f737afeb21a3227414f9dfd23862bf3ad5f883a23c` | ok |
| `model-00020-of-00021.safetensors` | 3 225 424 872 | sha256 (LFS) | `6ae74e2261e1e6589cc1f9e82aa4cb02c7cda3d60a7a76816bd27098a5de51da` | ok |
| `model-00021-of-00021.safetensors` | 3 889 712 984 | sha256 (LFS) | `e6379e7108900493e234856276c32250c113e4fc461511f72d6b1015441e6057` | ok |
| `model.safetensors.index.json` | 69 682 | git blob sha1 | `71195f1692d3b3ccc1d5e6d1c5942e0dedd01ceb` | ok |
| `preprocessor_config.json` | 390 | git blob sha1 | `2ea84a437d448ff71b08df68fdd949d5cc4ebb64` | ok |
| `tokenizer.json` | 12 807 982 | sha256 (LFS) | `5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42` | ok |
| `tokenizer_config.json` | 17 010 | git blob sha1 | `d544f2c3466dcba230307b542c0f70195346fe63` | ok |
| `video_preprocessor_config.json` | 385 | git blob sha1 | `3ba673a5ad7d4d13f54155ecd38b2a94a6dac8fe` | ok |
| `vocab.json` | 6 722 759 | git blob sha1 | `0aa0ce0658d60ac4a5d609f4eadb0e8e43514176` | ok |
