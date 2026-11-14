"""qwse-architecture-inspector: describe a checkpoint from its metadata only, and compare two checkpoints.

Sources (no weights are downloaded or read):
- a Hugging Face repo: config.json, the safetensors index and every shard's header via HTTP range requests
  (8-byte length + JSON header), tokenizer_config.json;
- a local safetensors directory or file: the same, read from disk;
- a local GGUF file: key/value metadata and the tensor table (gguf-py, memory-mapped).

  python -m qwse_p4.inspector hf Qwen/Qwen3.6-35B-A3B [--revision R] [--out DIR]
  python -m qwse_p4.inspector gguf path/model.gguf [--out DIR]
  python -m qwse_p4.inspector compare A.json B.json [--out DIR]

Output: <name>.arch.json (machine-readable) and <name>.arch.md (report).
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

HF = "https://huggingface.co"
ROOT = Path(__file__).resolve().parents[2]

# tensor-name patterns -> role (HF naming, then GGUF naming)
ROLE_PATTERNS = [
    ("router", r"(\.mlp\.gate\.weight$|\.router\.(weight|proj)|ffn_gate_inp\.weight$|\.gate\.wg\.weight$)"),
    ("router_bias", r"(e_score_correction_bias|router\.bias$|ffn_gate_inp\.bias$|exp_probs_b)"),
    ("shared_expert_gate", r"(shared_expert_gate\.weight$|ffn_gate_inp_shexp)"),
    ("shared_expert", r"(shared_expert(s)?\.|_shexp\.)"),
    ("expert", r"(\.experts\.\d+\.|\.experts\.(gate_up_proj|down_proj|gate_proj|up_proj)|_exps\.)"),
    ("dense_ffn", r"(\.mlp\.(gate_proj|up_proj|down_proj)\.weight$|ffn_(gate|up|down)\.weight$)"),
    ("linear_attention", r"(linear_attn|\.ssm_|\.mamba|delta|conv1d|A_log|dt_bias|ssm_(a|d|dt|conv|in|out|norm|beta|alpha))"),
    ("attention", r"(self_attn\.|\.attn_(q|k|v|output|qkv|q_norm|k_norm|gate)|\.attn\.)"),
    ("norm", r"(norm\.weight$|_norm\.weight$|norm$)"),
    ("embedding", r"(embed_tokens|token_embd|wte)"),
    ("output", r"(lm_head|^output\.weight$)"),
    ("mtp", r"(\.mtp\.|^mtp\.|nextn)"),
    ("vision", r"(visual\.|vision_|mm_|v\.blk|patch_embed)"),
]

CONFIG_KEYS = [
    "architectures", "model_type", "hidden_size", "intermediate_size", "moe_intermediate_size",
    "shared_expert_intermediate_size", "num_hidden_layers", "num_attention_heads", "num_key_value_heads",
    "head_dim", "num_experts", "num_local_experts", "n_routed_experts", "n_shared_experts", "num_experts_per_tok",
    "norm_topk_prob", "router_aux_loss_coef", "first_k_dense_replace", "moe_layer_freq", "decoder_sparse_step",
    "mlp_only_layers", "layer_types", "full_attention_interval", "linear_num_key_heads", "linear_num_value_heads",
    "linear_key_head_dim", "linear_value_head_dim", "vocab_size", "max_position_embeddings", "rope_theta",
    "rope_scaling", "tie_word_embeddings", "rms_norm_eps", "hidden_act", "torch_dtype", "sliding_window",
    "num_nextn_predict_layers", "mtp_num_hidden_layers", "q_lora_rank", "kv_lora_rank", "routed_scaling_factor",
    "topk_group", "n_group", "scoring_func",
]


# ---------------------------------------------------------------- readers

def _get(url: str, headers: dict | None = None, timeout: int = 60):
    import requests
    r = requests.get(url, headers=headers or {}, timeout=timeout)
    r.raise_for_status()
    return r


def parse_safetensors_header(raw: bytes) -> dict:
    """raw = the first bytes of a .safetensors file, at least 8 + header length."""
    if len(raw) < 8:
        raise ValueError("safetensors header: fewer than 8 bytes")
    (n,) = struct.unpack("<Q", raw[:8])
    if n > 100_000_000:
        raise ValueError(f"safetensors header: implausible length {n}")
    if len(raw) < 8 + n:
        raise ValueError(f"safetensors header: need {8 + n} bytes, got {len(raw)}")
    h = json.loads(raw[8:8 + n])
    h.pop("__metadata__", None)
    return {k: {"dtype": v["dtype"], "shape": v["shape"], "offsets": [8 + n + v["data_offsets"][0], 8 + n + v["data_offsets"][1]]}
            for k, v in h.items()}


def hf_tensors(repo: str, rev: str, files: list[str]) -> dict:
    out = {}
    for f in files:
        url = f"{HF}/{repo}/resolve/{rev}/{f}"
        head = _get(url, {"Range": "bytes=0-7"}).content
        (n,) = struct.unpack("<Q", head[:8])
        raw = _get(url, {"Range": f"bytes=0-{8 + n - 1}"}).content
        for k, v in parse_safetensors_header(raw).items():
            out[k] = {**v, "file": f}
    return out


def from_hf(repo: str, rev: str = "main") -> dict:
    info = _get(f"{HF}/api/models/{repo}/revision/{rev}").json()
    sha = info.get("sha", rev)
    names = [s["rfilename"] for s in info.get("siblings", [])]
    card = info.get("cardData") or {}
    cfg = _get(f"{HF}/{repo}/resolve/{sha}/config.json").json() if "config.json" in names else {}
    tok = {}
    if "tokenizer_config.json" in names:
        try:
            tok = _get(f"{HF}/{repo}/resolve/{sha}/tokenizer_config.json").json()
        except Exception:  # noqa: BLE001 - a broken tokenizer config is reported, not fatal
            tok = {"error": "unreadable"}
    if "chat_template.jinja" in names and not tok.get("chat_template"):
        try:
            tok["chat_template"] = _get(f"{HF}/{repo}/resolve/{sha}/chat_template.jinja").text
        except Exception:  # noqa: BLE001
            pass
    shards = sorted(n for n in names if n.endswith(".safetensors"))
    tensors = hf_tensors(repo, sha, shards) if shards else {}
    return {"source": "hf", "repo": repo, "revision": sha, "license": card.get("license"),
            "license_name": card.get("license_name"), "base_model": card.get("base_model"),
            "tags": info.get("tags", []), "gated": info.get("gated"), "config": cfg,
            "tokenizer": summarize_tokenizer(tok), "tensors": tensors, "files": names}


def from_local_safetensors(path: Path) -> dict:
    files = [path] if path.is_file() else sorted(path.glob("*.safetensors"))
    tensors = {}
    for f in files:
        with open(f, "rb") as fh:
            (n,) = struct.unpack("<Q", fh.read(8))
            fh.seek(0)
            raw = fh.read(8 + n)
        for k, v in parse_safetensors_header(raw).items():
            tensors[k] = {**v, "file": f.name}
    base = path if path.is_dir() else path.parent
    cfg = json.loads((base / "config.json").read_text()) if (base / "config.json").is_file() else {}
    tok = json.loads((base / "tokenizer_config.json").read_text()) if (base / "tokenizer_config.json").is_file() else {}
    return {"source": "local-safetensors", "repo": str(path), "revision": None, "config": cfg,
            "tokenizer": summarize_tokenizer(tok), "tensors": tensors}


def from_gguf(path: Path) -> dict:
    sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
    from gguf import GGUFReader
    r = GGUFReader(path, "r")
    kv = {}
    for k, f in r.fields.items():
        if k.startswith("tokenizer.ggml.") and k not in ("tokenizer.ggml.model", "tokenizer.ggml.pre"):
            kv[k] = f"<{len(f.data)} entries>"
            continue
        try:
            v = f.contents()
        except Exception:  # noqa: BLE001
            v = "<unreadable>"
        kv[k] = v if not isinstance(v, (list, tuple)) or len(v) <= 64 else f"<list of {len(v)}>"
    arch = kv.get("general.architecture", "?")
    cfg = {"model_type": arch, **{k[len(arch) + 1:]: v for k, v in kv.items() if k.startswith(arch + ".")}}
    tensors = {t.name: {"dtype": t.tensor_type.name, "shape": [int(x) for x in reversed(t.shape)],
                        "bytes": int(t.n_bytes)} for t in r.tensors}
    tok = {"vocab_size": len(r.fields["tokenizer.ggml.tokens"].data) if "tokenizer.ggml.tokens" in r.fields else None,
           "model": kv.get("tokenizer.ggml.model"), "pre": kv.get("tokenizer.ggml.pre"),
           "chat_template_has_think": "<think>" in str(kv.get("tokenizer.chat_template", ""))}
    return {"source": "gguf", "repo": str(path), "revision": None, "config": cfg, "gguf_kv": kv,
            "tokenizer": tok, "tensors": tensors}


def summarize_tokenizer(tok: dict) -> dict:
    tmpl = tok.get("chat_template") or ""
    if isinstance(tmpl, list):
        tmpl = " ".join(str(t.get("template", "")) for t in tmpl)
    added = tok.get("added_tokens_decoder") or {}
    specials = sorted({v.get("content") for v in added.values() if isinstance(v, dict)} - {None})
    return {"class": tok.get("tokenizer_class"), "n_added": len(added),
            "special_tokens": specials[:80],
            "chat_template_has_think": "<think>" in tmpl or "enable_thinking" in tmpl or "reasoning" in tmpl,
            "chat_template_has_tools": "tools" in tmpl, "eos": tok.get("eos_token"), "bos": tok.get("bos_token")}


# ---------------------------------------------------------------- analysis

def role_of(name: str) -> str:
    for role, pat in ROLE_PATTERNS:
        if re.search(pat, name):
            return role
    return "other"


def layer_of(name: str) -> int | None:
    """Decoder layer index; None for MTP heads, vision towers and non-layer tensors."""
    if re.search(r"(^|\.)(mtp|visual|vision_tower|vision_model)\.|nextn|^v\.", name):
        return None
    m = re.search(r"(?:layers|blk|h|block)\.(\d+)\.", name)
    return int(m.group(1)) if m else None


def n_elem(shape: list[int]) -> int:
    n = 1
    for s in shape:
        n *= int(s)
    return n


def analyze(d: dict) -> dict:
    cfg = d.get("config", {})
    text_cfg = cfg.get("text_config") or cfg  # multimodal wrappers keep the LM config inside
    roles = Counter()
    params = Counter()
    per_layer = defaultdict(Counter)
    expert_ids = defaultdict(set)
    shapes = defaultdict(set)
    for name, t in d["tensors"].items():
        r = role_of(name)
        roles[r] += 1
        params[r] += n_elem(t["shape"])
        L = layer_of(name)
        if L is not None:
            per_layer[L][r] += 1
            m = re.search(r"experts\.(\d+)\.", name)
            if m:
                expert_ids[L].add(int(m.group(1)))
        key = re.sub(r"\.\d+\.", ".N.", name)
        shapes[key].add(tuple(t["shape"]))
    moe_layers = sorted(L for L, c in per_layer.items() if c["expert"] or c["router"])
    dense_layers = sorted(L for L, c in per_layer.items() if c["dense_ffn"] and not c["expert"])
    lin_layers = sorted(L for L, c in per_layer.items() if c["linear_attention"])
    att_layers = sorted(L for L, c in per_layer.items() if c["attention"])
    n_exp = {L: len(v) for L, v in expert_ids.items()}
    g = lambda *ks: next((text_cfg.get(k) for k in ks if text_cfg.get(k) is not None), None)  # noqa: E731
    summary = {
        "architecture": (cfg.get("architectures") or [cfg.get("model_type")])[0],
        "model_type": text_cfg.get("model_type", cfg.get("model_type")),
        "hidden_size": g("hidden_size", "embedding_length"),
        "layers": g("num_hidden_layers", "block_count"),
        "experts": g("num_experts", "num_local_experts", "n_routed_experts", "expert_count"),
        "experts_per_token": g("num_experts_per_tok", "expert_used_count"),
        "shared_experts": g("n_shared_experts", "expert_shared_count"),
        "expert_ffn": g("moe_intermediate_size", "expert_feed_forward_length"),
        "shared_expert_ffn": g("shared_expert_intermediate_size", "expert_shared_feed_forward_length"),
        "dense_ffn": g("intermediate_size", "feed_forward_length"),
        "attention_heads": g("num_attention_heads", "attention.head_count"),
        "kv_heads": g("num_key_value_heads", "attention.head_count_kv"),
        "head_dim": g("head_dim", "attention.key_length"),
        "vocab_size": g("vocab_size") or d.get("tokenizer", {}).get("vocab_size"),
        "context": g("max_position_embeddings", "context_length"),
        "full_attention_interval": g("full_attention_interval"),
        "tie_word_embeddings": g("tie_word_embeddings"),
        "moe_layers": moe_layers, "dense_ffn_layers": dense_layers,
        "linear_attention_layers": lin_layers, "attention_layers": att_layers,
        "experts_seen_per_layer": sorted(set(n_exp.values())) if n_exp else [],
        "tensor_count_by_role": dict(roles),
        "params_by_role_billions": {k: round(v / 1e9, 3) for k, v in params.items()},
        "total_params_billions": round(sum(params.values()) / 1e9, 3),
    }
    e, k = summary["experts"], summary["experts_per_token"]
    if e and k and params.get("expert"):
        active = sum(v for r, v in params.items() if r != "expert") + params["expert"] * k / e
        summary["active_params_billions_est"] = round(active / 1e9, 3)
    summary["config_subset"] = {k_: text_cfg.get(k_) for k_ in CONFIG_KEYS if text_cfg.get(k_) is not None}
    summary["tensor_shapes"] = {k_: sorted(list(map(list, v))) for k_, v in sorted(shapes.items())}
    return summary


def compare(a: dict, b: dict) -> dict:
    """Dimensional comparison and a compatibility class (1 direct, 2 partial, 3 weak, 4 incompatible).
    Dimensional only: functional compatibility needs activations (qwse_p4.matcher)."""
    sa, sb = a["summary"], b["summary"]
    keys = ["architecture", "model_type", "hidden_size", "layers", "experts", "experts_per_token", "shared_experts",
            "expert_ffn", "shared_expert_ffn", "attention_heads", "kv_heads", "head_dim", "vocab_size",
            "full_attention_interval"]
    diff = {k: (sa.get(k), sb.get(k)) for k in keys if sa.get(k) != sb.get(k)}
    same_layout = sa.get("linear_attention_layers") == sb.get("linear_attention_layers")
    ta, tb = a.get("tokenizer", {}), b.get("tokenizer", {})
    shared_specials = len(set(ta.get("special_tokens", [])) & set(tb.get("special_tokens", [])))
    common = set(sa["tensor_shapes"]) & set(sb["tensor_shapes"])
    same_shape = [k for k in common if sa["tensor_shapes"][k] == sb["tensor_shapes"][k]]
    same_tensor_names = len(common)
    if sa.get("hidden_size") == sb.get("hidden_size") and sa.get("expert_ffn") == sb.get("expert_ffn") \
            and sa.get("vocab_size") == sb.get("vocab_size") and same_layout \
            and sa.get("layers") == sb.get("layers") and sa.get("experts") == sb.get("experts"):
        cls, why = 1, "same dimensions, layer layout, expert count and vocabulary"
    elif sa.get("hidden_size") == sb.get("hidden_size") and sa.get("vocab_size") == sb.get("vocab_size"):
        cls, why = 2, "same residual width and vocabulary; experts/layers differ (mapping or reshaping needed)"
    elif sa.get("hidden_size") and sb.get("hidden_size"):
        cls, why = 3, "different residual width or vocabulary: needs a learned-free projection between spaces"
    else:
        cls, why = 4, "not enough structure in common"
    if sa.get("model_type") != sb.get("model_type") and cls < 3:
        why += "; different model_type: check norms, routing and attention semantics"
    return {"a": a.get("repo"), "b": b.get("repo"), "dimensional_class": cls, "reason": why,
            "differences": diff, "same_layer_layout": same_layout, "shared_special_tokens": shared_specials,
            "common_tensor_patterns": same_tensor_names, "same_shape_patterns": len(same_shape),
            "note": "dimensional compatibility does not imply functional compatibility"}


# ---------------------------------------------------------------- reports

def md_report(d: dict) -> str:
    s = d["summary"]
    lines = [f"# {d.get('repo')}", "", f"- source: {d.get('source')}, revision `{d.get('revision')}`",
             f"- licence: {d.get('license')} {d.get('license_name') or ''}".rstrip(),
             f"- base model: {d.get('base_model')}", ""]
    lines += ["| field | value |", "|---|---|"]
    for k in ["architecture", "model_type", "hidden_size", "layers", "experts", "experts_per_token",
              "shared_experts", "expert_ffn", "shared_expert_ffn", "dense_ffn", "attention_heads", "kv_heads",
              "head_dim", "vocab_size", "context", "full_attention_interval", "total_params_billions",
              "active_params_billions_est"]:
        if s.get(k) is not None:
            lines.append(f"| {k} | {s[k]} |")
    lines += ["", f"- MoE layers: {len(s['moe_layers'])}; dense-FFN layers: {len(s['dense_ffn_layers'])}; "
              f"linear-attention layers: {len(s['linear_attention_layers'])}; attention layers: "
              f"{len(s['attention_layers'])}",
              f"- parameters by role (B): {s['params_by_role_billions']}",
              f"- tokenizer: {d.get('tokenizer')}", ""]
    return "\n".join(lines)


def write(d: dict, out: Path, name: str) -> tuple[Path, Path]:
    out.mkdir(parents=True, exist_ok=True)
    j, m = out / f"{name}.arch.json", out / f"{name}.arch.md"
    j.write_text(json.dumps(d, indent=1, default=str))
    m.write_text(md_report(d) if "summary" in d else "\n".join(
        [f"# {d['a']} vs {d['b']}", "", f"- class {d['dimensional_class']}: {d['reason']}",
         f"- differences: {d['differences']}", f"- {d['note']}"]))
    return j, m


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "__", s)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-architecture-inspector")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("hf"); p.add_argument("repo"); p.add_argument("--revision", default="main")
    p = sub.add_parser("local"); p.add_argument("path", type=Path)
    p = sub.add_parser("gguf"); p.add_argument("path", type=Path)
    p = sub.add_parser("compare"); p.add_argument("a", type=Path); p.add_argument("b", type=Path)
    for s in sub.choices.values():
        s.add_argument("--out", type=Path, default=ROOT / "analysis/phase4/architectures")
    a = ap.parse_args(argv)
    if a.cmd == "compare":
        A, B = json.loads(a.a.read_text()), json.loads(a.b.read_text())
        r = compare(A, B)
        j, m = write(r, a.out, safe_name(f"{Path(a.a).stem}__vs__{Path(a.b).stem}").replace(".arch", ""))
        print(json.dumps({k: r[k] for k in ("dimensional_class", "reason", "differences")}, indent=1, default=str))
        return 0
    d = from_hf(a.repo, a.revision) if a.cmd == "hf" else from_gguf(a.path) if a.cmd == "gguf" \
        else from_local_safetensors(a.path)
    d["summary"] = analyze(d)
    j, m = write(d, a.out, safe_name(a.repo if a.cmd == "hf" else a.path.stem))
    s = d["summary"]
    print(f"{d.get('repo')}: {s['architecture']} hidden {s['hidden_size']} layers {s['layers']} experts "
          f"{s['experts']}/{s['experts_per_token']} expert_ffn {s['expert_ffn']} params {s['total_params_billions']}B "
          f"active~{s.get('active_params_billions_est')}B licence {d.get('license')} -> {j}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
