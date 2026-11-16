"""code-hard-v1 / code-hard-heldout-v1 freeze (2026-11-16, before any model run on them).
Protocol fixed before the baseline: bench_quality.py, greedy (temperature 0), thinking off, n_predict 4096, context
32768, one attempt per item. Target: +30 % over the base on DEV: ceil(1.3 * base) / 24; if that exceeds 24 the
target cannot be measured and a revision is proposed before use. The held-out split is run only for the final
confirmation; its 128-bit seed stays in the unpublished benchmarks/sealed/."""

TASK_SET_VERSION = "code-hard-v1"
DEV_SEED = 9100
FAMILIES = {'A': 5, 'B': 5, 'C': 5, 'D': 4, 'E': 5}
FILES = {
    "benchmarks/tasks/code_hard_gen.py": "75cc06a3242bd61a034c8bfe2597d048073bc8e7058c9c2aca548b6448dd4d09",
    "benchmarks/tasks/code_hard.py": "b0f708602df15fa85e473a749a86120688eae4c6cb4da16f5af4203b0bf05059",
    "benchmarks/tasks/code_hard_heldout.py": "f0d057387232b6c015800d7ea86510cd2a917c82a6542338922752dac2131c02",
    "benchmarks/tasks/check_code_hard.py": "97c977355030e8ec04095ce318b693e3ead384026fa48a17cb22baf406333df7"
}
DEV_ITEMS_SHA256 = "d97669ccf8d152d7dd750000504c7ab8a10f62f75ca36d298efa46a3a693a219"
HELDOUT_ITEMS_SHA256 = "542eb897f5209b7e39e54c204995b9d2d7199573c18d559671196b341731f807"
CHECKS = "check_code_hard.py: references pass; buggy (debug) and untouched (multi-file) code fail; every planned single bug detected; no prompt shared between splits; disjoint debug functions; 0 shared 13-word windows with 32 benchmark and calibration texts"
