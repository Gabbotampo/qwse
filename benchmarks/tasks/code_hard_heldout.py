"""code-hard-heldout-v1: the held-out split of code-hard (same families and counts, held-out debug pool), built
from a 128-bit secret seed kept only in the unpublished local file benchmarks/sealed/code_hard_heldout_seed.txt.
Not run before the final confirmation."""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("code_hard_gen", Path(__file__).with_name("code_hard_gen.py"))
_g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_g)

TASK_SET_VERSION = "code-hard-heldout-v1"
SEED = int((Path(__file__).resolve().parents[2] / "benchmarks/sealed/code_hard_heldout_seed.txt").read_text().split()[0], 16)
TASKS = [{**t, "id": t["id"].replace("ch_", "chh_")} for t in _g.build(SEED, "heldout")]
