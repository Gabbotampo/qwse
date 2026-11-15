"""agent-dev-24-v1 runner: the frozen agent-v1 harness (harness.py, unchanged) on the 12 repositories of
tasks_dev24.py; run once per seed in tasks_dev24.SEEDS (1 and 2). Results under results/<tag>/seed<N>.

  python benchmarks/agent/harness_dev24.py --self-test
  python benchmarks/agent/harness_dev24.py --model M --tag T --seed 1
Refuses to run if a frozen file differs from benchmarks/agent/agent_dev24_manifest.py.
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent_dev24_manifest as manifest  # noqa: E402
import harness  # noqa: E402
import tasks_dev24  # noqa: E402

for rel, h in manifest.FILES.items():
    if hashlib.sha256((HERE.parents[1] / rel).read_bytes()).hexdigest() != h:
        raise SystemExit(f"{rel} differs from the agent-dev-24-v1 freeze")
held_out = {t["id"] for t in harness.TASKS}
assert not held_out & {t["id"] for t in tasks_dev24.TASKS}
harness.TASKS = tasks_dev24.TASKS
harness.TASK_SET_VERSION = tasks_dev24.TASK_SET_VERSION

if __name__ == "__main__":
    if "--seed" in sys.argv and int(sys.argv[sys.argv.index("--seed") + 1]) not in tasks_dev24.SEEDS:
        raise SystemExit(f"agent-dev-24-v1 is frozen with seeds {tasks_dev24.SEEDS}")
    raise SystemExit(harness.main())
