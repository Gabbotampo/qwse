# Phase 3 — web research on speed optimisations (2026-11-12)

*English translation of `PHASE3_SPEED_RESEARCH.md` (2026-12-03). The Italian original is the reference.*

[V] verified on our system · [W] web source, to be verified · [I] interpretation.

## Ollama: speculative decoding in the Modelfile
- [V] Ollama's parser (`parser/parser.go`, main branch) accepts the command **`DRAFT <path>`** beside `FROM`. The
  installed 0.40.16 binary contains `DraftModelPath`, `draft_num_predict`, `DFlashDraftModel` and passes
  `--spec-type` to its own llama-server.
- [W] Documentation (docs.ollama.com/modelfile): `PARAMETER draft_num_predict N`, the tokens proposed per step; 4 by
  default with a separate draft, 0 to disable.
- [V] A message in the binary: quantising the draft during `ollama create` applies only to imports from safetensors,
  so a GGUF draft must be quantised first with the llama.cpp tools.
- [I] The best speculative configuration found with llama-server can probably be installed in Ollama too
  (`FROM e16.gguf` + `DRAFT draft.gguf`). To be verified on a copy with a test name.

## Speculative decoding on an iGPU / shared memory
- [W] On bandwidth-bound unified memory, DFlash gives 2–2.7× on Strix Halo with dense models (sleepingrobots.com). In
  the paper (arXiv 2602.06036) Qwen3-8B reaches 4.9× greedy on a GPU.
- [W] Optimal draft depth about 3 on both an iGPU and a discrete GPU, with a classic draft.
- [V] On our hardware, verifying k tokens costs 1.11× (k = 2), 1.31× (3), 1.62× (4) and 2.8× (6) the cost of one
  token: DFlash's full block of 16 costs about 3.9×, so a low n-max is better.

## Vulkan / RADV
- [W] `RADV_PERFTEST=nogttspillas`: reported as a RADV performance fix with llama.cpp. It is only an environment
  variable: queued (R3).
- [W] Upstream llama.cpp: 369 commits after our base (39febd2ad, 28/10). The Vulkan changes are mostly about
  RDNA3/4, Intel and NVIDIA (small-n split-K for RDNA, Intel FA). Nothing specific to GCN/Vega in decoding. A build of
  `origin/master` (a8575a3ef) in `tools/llama.cpp-up`, measurement queued (R3b).
- [W] Vulkan FA in decoding on small GPUs remains a known weak point. In our base split_k depends on the number of
  CUs, hence the patch `GGML_VK_FA_WG_PER_CORE` (B2).

## GPU memory (GTT) for 32k
- [W] On recent kernels the iGPU's shared memory limit depends on TTM (`ttm.pages_limit`, `ttm.page_pool_size`, in
  4 KiB pages). `amdgpu.gttsize` is deprecated. Default about 50 % of RAM, here 7.49 GiB.
- [I] Raising it (for example to about 10 GiB) would fit a 32k target + a draft on the GPU. It is a **change of the
  kernel command line**, so a system configuration: only with the user's explicit consent, and only if measurements
  show a gain that justifies it.

## Sources
- https://docs.ollama.com/modelfile.md
- https://raw.githubusercontent.com/ollama/ollama/main/parser/parser.go
- https://runaihome.com/blog/ollama-034-speculative-decoding-default-home-lab-2026/
- https://sleepingrobots.com/dreams/beellama-dflash-strix-halo
- https://arxiv.org/html/2602.06036
- https://github.com/ggml-org/llama.cpp/discussions/10879
- https://github.com/ggml-org/llama.cpp/discussions/12629
- https://www.jeffgeerling.com/blog/2025/increasing-vram-allocation-on-amd-ai-apus-under-linux/
- https://elektricm.github.io/amd-bc250-docs/drivers/environment
