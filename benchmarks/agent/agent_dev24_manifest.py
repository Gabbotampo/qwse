"""agent-dev-24-v1 freeze (2026-11-15, before any evaluation): sha256 of every file the suite depends on, and of
every repository (issue, commands, files, hidden tests, solution as canonical JSON). harness_dev24.py refuses to run
if a file differs. The sha256 of this manifest itself is in FROZEN_agent-dev-24-v1.sha256 (project root)."""

TASK_SET_VERSION = "agent-dev-24-v1"
SEEDS = (1, 2)
EPISODES = 24
CHECKS = {
    "self_test": "harness_dev24.py --self-test: 12/12 initial repositories fail, solutions pass hidden and visible tests",
    "contamination": "benchmarks/agent/check_dev24.py: 0 shared 13-word windows with held-out agent-v1, agent-dev-v1, "
                     "coding-v1/v2, HumanEval, probes, zh/ctx DEV, XSTest, nll and calibration texts",
    "held_out_overlap": "no id collision; no shared function or class name beyond generic ones (main, parse, render)",
    "manual": "initial failure reasons read for each new repository (2026-11-15); two first drafts (a notes CLI with "
              "add/list and an invoice-tax rename) were replaced because their topics were close to held-out "
              "py_todo_json_format and py_ledger_rounding",
}
FILES = {
    "benchmarks/agent/harness.py": "289be7b4575b160c8ba1267654416a94bad7b825435813c60816b2214a3eaf12",
    "benchmarks/agent/tasks_dev.py": "bc186e7ae58b4113a123eb567d2971ace6088734d4ba781a2db24cc4a18ba4ce",
    "benchmarks/agent/tasks_dev24_new.py": "10edaaac88d92445372cdb81ab1b53960950ff77fc25c39fa3fbd71d821002ac",
    "benchmarks/agent/tasks_dev24.py": "fd0d812e73b87f33ad3a8fb20ec7bd3ca7feb367e8ee3a5e986728ee27b33038",
    "benchmarks/agent/check_dev24.py": "d896ab4747b529f8189cd6306726e4f5a7ebf6408cf6b377e8de655a2847ef59"
}
REPOSITORIES = [
    {
        "id": "dev_py_inventory_holds",
        "category": "multi-file bug",
        "language": "python",
        "sha256": "6eb9e4c62dd329b3244b4e3cc96cf5d0db34c9a84a3e8489bc53e2393bbc6f28",
        "provenance": "agent-dev-v1 (benchmarks/agent/tasks_dev.py), written 2026-11-14 by Claude (Anthropic), imported unchanged"
    },
    {
        "id": "dev_py_report_markdown",
        "category": "feature",
        "language": "python",
        "sha256": "89728d795d50ead58a027abffc7e692d41a303d425d7dd40780629f2671b3a5f",
        "provenance": "agent-dev-v1 (benchmarks/agent/tasks_dev.py), written 2026-11-14 by Claude (Anthropic), imported unchanged"
    },
    {
        "id": "dev_js_router_params",
        "category": "multi-file bug",
        "language": "javascript",
        "sha256": "6d0651cffa7ef53287ac330f35042ec9d66d4af4593406c696ec05390eda54af",
        "provenance": "agent-dev-v1 (benchmarks/agent/tasks_dev.py), written 2026-11-14 by Claude (Anthropic), imported unchanged"
    },
    {
        "id": "dev_py_units_imperial",
        "category": "coordinated change",
        "language": "python",
        "sha256": "6437b17657cd7b957cbe4421604b25e290b3d7872ba750afb13064f9a02e03b4",
        "provenance": "agent-dev-v1 (benchmarks/agent/tasks_dev.py), written 2026-11-14 by Claude (Anthropic), imported unchanged"
    },
    {
        "id": "dev24_py_csv_import_trace",
        "category": "stack trace",
        "language": "python",
        "sha256": "cc81736e2da7b1dbac5f336fa8096c9a1924c6c4dd2ed36c851ba2e1b4dc5f80",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_py_textkit_rename",
        "category": "refactor",
        "language": "python",
        "sha256": "46ae32cab8384deb193fd057a221d4fe9296abbef67ddc2bd388a4342bca0baf",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_py_memo_calls",
        "category": "performance debugging",
        "language": "python",
        "sha256": "541959e12d973a3d96140b168236c41d9c46c10b82b2791237ba776cfd60e2bc",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_py_monthly_schedule",
        "category": "multi-file bug",
        "language": "python",
        "sha256": "572982b43f3dcea3548a2a576024b8d30b17eed445020ece87333cd8fb211e15",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_py_build_order",
        "category": "feature",
        "language": "python",
        "sha256": "f56f8b2dacd81c88d2360f150e19336e9bc620a195c6d33c8508d4fde2bddeea",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_js_template_render",
        "category": "multi-file bug",
        "language": "javascript",
        "sha256": "f5011a18796f145997b75284318639550333b8551b57aff5a9475e109e76c55e",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_c_bitset",
        "category": "multi-file bug",
        "language": "c",
        "sha256": "06c10222b1b921816e0ff8bfae6910f37241680b50801cfae26d38595f51553f",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    },
    {
        "id": "dev24_py_latency_p95",
        "category": "repository understanding",
        "language": "python",
        "sha256": "1ba9b1d2adca2c032e52a9f267efff8a6e990e1c863e7e49947e1df51add36c4",
        "provenance": "new for agent-dev-24-v1, written 2026-11-15 by Claude (Anthropic) for QWSE; not derived from any benchmark or held-out repository"
    }
]
