"""ctx32k-dev-v2 (APPROVED by the owner and FROZEN 2026-11-16, before any run): ctx32k-dev-v1 re-sized with the real
tokenizer.

ctx32k-dev-v1 was sized with the llama.cpp test vocabulary ggml-vocab-qwen35.gguf, which counts 9 % fewer tokens
than Qwen3.6's tokenizer: its prompts are ~32.2k real tokens and, with the frozen 2048 answer tokens, exceed the
32 768-token context (janas-server: context_length_exceeded). v1 was never run, so no result has been seen.
v2 uses the same generator, seeds, depths and pass rule; only TARGET_CHARS changes, so that each prompt is about
29.6k real tokens (prompt + 2048 <= 32 768). Verified with the official Qwen3.6 tokenizer (tokenizer.json of
Qwen/Qwen3.6-35B-A3B at 345d467b, sha256 5f9e4d49...): 29 743 / 29 816 / 29 607 tokens for the whole serialized
prompt, which is identical to the official chat template's output (user message, no system message, thinking
off); the base GGUF tokenizer and janas-server give the same counts. Runner: scripts/run_ctx32k_dev_v2.sh.
"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("ctx32k_v1", Path(__file__).with_name("ctx32k_dev.py"))
_v1 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_v1)

TASK_SET_VERSION = "ctx32k-dev-v2"
TARGET_CHARS = 97_000    # 3.34 characters per real token on this text (107 713 chars -> 32 230 tokens with the template)
MAX_PROMPT_TOKENS = 30_400
TASKS = [_v1.build(s, d, TARGET_CHARS) for s, d in zip(_v1.SEEDS, _v1.DEPTHS)]
for _t in TASKS:
    _t["id"] = _t["id"].replace("ctx32k_", "ctx32k2_")


def check(score_exec) -> bool:
    ok = True
    for t in TASKS:
        good, bad = score_exec(t, t["reference"])["passed"], score_exec(t, t["stale_code"])["passed"]
        ok &= good and not bad
    return ok
