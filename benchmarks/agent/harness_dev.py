"""agent-dev-v1 runner: the frozen agent-v1 harness (harness.py, unchanged) on the 4 DEV repositories of
tasks_dev.py. Same tools, prompt, limits and sampling; results under results/<tag>/seed<N> with task_set agent-dev-v1.

  python benchmarks/agent/harness_dev.py --self-test
  python benchmarks/agent/harness_dev.py --model M --tag T --seed 1
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402
import tasks_dev  # noqa: E402

held_out = {t["id"] for t in harness.TASKS}
assert not held_out & {t["id"] for t in tasks_dev.TASKS}
harness.TASKS = tasks_dev.TASKS
harness.TASK_SET_VERSION = "agent-dev-v1"

if __name__ == "__main__":
    raise SystemExit(harness.main())
