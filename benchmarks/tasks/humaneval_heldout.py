"""HumanEval heldout split as a QWSE task set (see humaneval_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from humaneval_common import build  # noqa: E402

TASK_SET_VERSION = "humaneval-heldout-v1"
TASKS = build("heldout")
