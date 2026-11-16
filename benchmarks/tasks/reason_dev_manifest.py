"""reason-dev-v1 / reason-heldout-v1 freeze (RET preparation, 2026-11-15, before any model run).
FILES: sha256 of the generator, the metrics and their tests. DEV_ITEMS_SHA256 / HELDOUT_ITEMS_SHA256: sha256 of the
generated items (id, prompt, answer). The held-out seed is a 128-bit secret kept only in the unpublished local file
benchmarks/sealed/reason_heldout_seed.txt; the held-out items stay in benchmarks/sealed/ and are not run before the
final confirmation. Counting rules and the paired test: benchmarks/harness/reason_metrics.py (module docstring)."""

TASK_SET_VERSION = "reason-dev-v1"
DEV_SEED = 7100
ITEMS_PER_SPLIT = 48
CELLS = "6 areas x 2 tiers x 4 problems; 2 seeds per problem; the problem is the statistical unit"
FILES = {
    "benchmarks/tasks/reason_dev.py": "162f9acb814b34355285aba3e8308468367972aedb43c09e44dec3a7a9765c1b",
    "benchmarks/harness/reason_metrics.py": "1b1944a3fa3659e485aceecc5569cd174b28bb9efc4ffe0166aba3b404a77dc9",
    "phase4/tests/test_reason_dev.py": "6f7b39a77424f49096782739440a6fff534895777c8473fb2d854d340ef359f9"
}
DEV_ITEMS_SHA256 = "46a41261123beecd1df097feda07b43fadb3f88701e669ad59cf8f5c84feb99f"
HELDOUT_ITEMS_SHA256 = "5b475250287181f192669b090d72c60056706e787a4eae2d5f9d7c9a1a30b3c8"
CHECKS = {
    "self_test": "both splits deterministic; every answer re-checked independently (logic: Python evaluation of the "
                 "formula; code: execution; debug: the faulty function fails its tests and the one-line fix passes; "
                 "planning: a second longest-path implementation); all 30 debug mutations detected by their tests",
    "isolation": "no prompt shared between splits; the two splits use disjoint debug functions",
    "contamination": "0 shared 13-word windows with 63 benchmark and calibration texts",
    "limits": "the held-out split tests new instances of the same task types, not new task types",
    "amendment_2026-11-16": "reason_metrics.py: token counting switched, before any use, from the llama.cpp test "
                            "vocabulary (ggml-vocab-qwen35.gguf, 9 % fewer tokens than the real tokenizer) to the base "
                            "model's own GGUF; items and their hashes unchanged",
}
