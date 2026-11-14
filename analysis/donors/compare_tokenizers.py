"""Compare the tokenizer config / special tokens of a donor with Qwen3-8B (E17 sanity check, Phase 3)."""
import json
from pathlib import Path

H = Path(__file__).resolve().parents[2] / "checkpoints/e13/hf"
a = json.loads((H / "Qwen__Qwen3-8B/tokenizer_config.json").read_text())
b = json.loads((H / "deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/tokenizer_config.json").read_text())
ta = {int(k): v["content"] for k, v in a.get("added_tokens_decoder", {}).items()}
tb = {int(k): v["content"] for k, v in b.get("added_tokens_decoder", {}).items()}
diff = sorted(k for k in set(ta) | set(tb) if ta.get(k) != tb.get(k))
print("added tokens Qwen", len(ta), "DeepSeek", len(tb), "different ids", len(diff))
for k in diff:
    print(f"  id {k}: Qwen={ta.get(k)!r} DeepSeek={tb.get(k)!r}")
for key in ("bos_token", "eos_token", "pad_token"):
    print(key, a.get(key), "|", b.get(key))
print("chat template differs:", a.get("chat_template") != b.get("chat_template"))
