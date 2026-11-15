"""agent-dev-24-v1: 12 DEV repositories x 2 seeds = 24 episodes (Phase 4, owner's authorisation of 2026-11-15).
= the 4 agent-dev-v1 repositories (tasks_dev.py, imported unchanged) + the 8 of tasks_dev24_new.py.
Frozen in benchmarks/agent/agent_dev24_manifest.py (sha256 of every file) before any evaluation."""
import tasks_dev
import tasks_dev24_new

TASK_SET_VERSION = "agent-dev-24-v1"
SEEDS = (1, 2)
TASKS = tasks_dev.TASKS + tasks_dev24_new.TASKS
assert len(TASKS) == 12 and len({t["id"] for t in TASKS}) == 12
