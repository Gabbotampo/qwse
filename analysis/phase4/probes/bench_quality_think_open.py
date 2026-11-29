"""Probe-only wrapper (2026-11-28): runs benchmarks/harness/bench_quality.py unchanged, except that with --think the
prompt ends with "<think>\n", as Qwen3.6's own template does for enable_thinking=True. Without it the frozen harness's
--think prompt ("<|im_start|>assistant\n") lets Qwen3.6 skip reasoning (probe P1 first attempt: same tokens as no-think).
Also raises the per-request timeout to 5400 s. Not used by any frozen suite."""
import runpy
import sys
from pathlib import Path

H = Path(__file__).resolve().parents[3] / "benchmarks/harness"
sys.path.insert(0, str(H))
import common  # noqa: E402

_orig = common.chatml


def chatml(user, system=None, think=False):
    return _orig(user, system, think) + ("<think>\n" if think else "")


common.chatml = chatml
# 16k thinking tokens at ~7 tok/s take ~40 min: the harness's 1800 s request timeout is raised for the probe only
_complete = common.LlamaServer.complete


def complete(self, *a, timeout=5400, **kw):
    return _complete(self, *a, timeout=timeout, **kw)


common.LlamaServer.complete = complete
sys.argv[0] = str(H / "bench_quality.py")
runpy.run_path(str(H / "bench_quality.py"), run_name="__main__")
