"""Upload the distributable QWSE variants (every E-series model except the Nemotron-derived E16) to one Hugging Face
model repository, then verify every file on the server against the sha256 recorded in its MANIFEST.json.

  python scripts/upload_hf_variants.py --repo <user>/qwse-variants [--private] [--dry-run]

Requires `hf auth login` done by the user (a write token); this script never handles the token.
Local files are only read: the staging folder holds symlinks, nothing is copied or deleted.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
LOCAL = ROOT / "models/experimental"
ARCHIVE = Path("$QWSE_DATA/QWSE/models_experimental")
STAGE = ROOT / "checkpoints/hf_upload_staging"
PAPER = "https://github.com/Gabbotampo/qwse"

# name -> (what it is, licence of the weights)
VARIANTS = {
    "e5_zero_jako_specific": ("E5: Japanese/Korean-specific FFN neurons zeroed", "apache-2.0"),
    "e5c_e5b_plus_jako_off": ("E5c: dead neurons removed (E5b) and Japanese/Korean neurons off", "apache-2.0"),
    "e6_prune5": ("E6: activation-guided FFN pruning, 5 % per layer, on E5b", "apache-2.0"),
    "e6_prune10": ("E6: activation-guided FFN pruning, 10 % per layer, on E5b", "apache-2.0"),
    "e6_prune20": ("E6: activation-guided FFN pruning, 20 % per layer, on E5b", "apache-2.0"),
    "e6_prune5_reason": ("E6r: reasoning-aware importance, 5 % pruning", "apache-2.0"),
    "e6c_prune5_jako_off": ("E6c: 5 % pruning with Japanese/Korean neurons off", "apache-2.0"),
    "e10a_e6c_gateup_q3k": ("E10a: E6c with FFN gate/up at Q3_K", "apache-2.0"),
    "e10b_e6c_ffn_q3k": ("E10b: E6c with the whole FFN at Q3_K", "apache-2.0"),
    "e12_refl_l28_a0.5": ("E12: steering bias against circular reflection (layer 28, alpha 0.5)", "apache-2.0"),
    "e14_e6r_e12": ("E14: E6r pruning + E12 steering bias", "apache-2.0"),
    "e13_swe-lego-qwen3-8b_lam0": ("E13: rebuilt from Qwen3-8B BF16 + abliteration, one imatrix Q4_K_M (lambda 0)", "apache-2.0"),
    "e13_swe-lego-qwen3-8b_lam0.5": ("E13: interpolation towards SWE-Lego-Qwen3-8B, lambda 0.5", "apache-2.0"),
    "e13_swe-lego-qwen3-8b_lam1": ("E13: SWE-Lego-Qwen3-8B with the abliteration applied (lambda 1)", "apache-2.0"),
    "e15a_bf16_e12": ("E15a: BF16 rebuild (lambda 0) + E12 steering bias", "apache-2.0"),
    "e15b_bf16_prune_e12": ("E15b: E15a minus the E5b and E6r neurons", "apache-2.0"),
    "e15c_bf16_prune": ("E15c: BF16 rebuild with E5b and E6r neurons removed", "apache-2.0"),
    "e17_deepseek_lam0.15": ("E17: interpolation towards DeepSeek-R1-0528-Qwen3-8B, lambda 0.15 (selected)", "apache-2.0 + mit"),
    "e17_deepseek_lam0.3": ("E17: interpolation towards DeepSeek-R1-0528-Qwen3-8B, lambda 0.3", "apache-2.0 + mit"),
    "e17_deepseek_lam0.4": ("E17: interpolation towards DeepSeek-R1-0528-Qwen3-8B, lambda 0.4", "apache-2.0 + mit"),
}


def find(name: str) -> Path:
    for base in (LOCAL, ARCHIVE):
        if (base / name / "model.gguf").is_file():
            return base / name
    raise FileNotFoundError(name)


def needs(model: Path) -> list[str]:
    """Which project patches of llama.cpp the file needs (llama.cpp-patches/ in the GitHub repository)."""
    from gguf import GGUFReader
    r = GGUFReader(model, "r")
    out = []
    ffn = r.fields.get("qwen3.feed_forward_length")
    if ffn is not None and len(ffn.data) > 1:
        out.append("0001 per-layer FFN width")
    if any(t.name.endswith("ffn_down.bias") for t in r.tensors):
        out.append("0005 ffn_down bias")
    return out


def scrub(obj):
    s = json.dumps(obj, indent=1, ensure_ascii=False)
    s = re.sub(r"?", "", s).replace("~", "~")
    return s


def card(rows: list[dict]) -> str:
    lines = [
        "---", "license: other", "license_name: apache-2.0-and-mit", "base_model:", "- Qwen/Qwen3-8B",
        "tags:", "- gguf", "- qwen3", "- abliterated", "- weight-space-editing", "---", "",
        "# QWSE variants",
        "",
        "**Code, benchmarks, results and paper:** " + PAPER + " (paper: `paper/QWSE_paper_en.pdf`).",
        "",
        "GGUF Q4_K_M (and two Q3_K) models built in the QWSE study: improving a local 8B coding model on a laptop",
        "through closed-form weight edits and runtime changes, **without any training**. Every file is a",
        "research artefact; the code, benchmarks, results and paper are at " + PAPER + ".",
        "",
        "The starting model is `huihui-ai/Huihui-Qwen3-8B-abliterated-v2` (Apache-2.0), an abliterated, i.e.",
        "uncensored, Qwen3-8B. All variants keep that property.",
        "",
        "The Nemotron-derived E16 models are **not** included (NVIDIA Open Model License).",
        "",
        "Made by Gabbotampo with Claude (Claude Opus 5.5, Anthropic) in Claude Code, which wrote the code and",
        "applied every weight edit as a closed-form script.",
        "",
        "## Files",
        "",
        "| folder | what | licence | needs project patch | bytes | sha256 |",
        "|---|---|---|---|---:|---|",
    ]
    for r in rows:
        lines.append(f"| `{r['name']}` | {r['what']} | {r['licence']} | {', '.join(r['needs']) or 'no'} | "
                     f"{r['bytes']} | `{r['sha256']}` |")
    lines += [
        "",
        "Each folder has `model.gguf` and `MANIFEST.json`, the build record (formula, inputs, removed neurons,",
        "output sha256).",
        "",
        "## Running",
        "",
        "Files without patches run on stock llama.cpp and Ollama. Files marked with a patch need llama.cpp built",
        "with the patch of the same number from `llama.cpp-patches/` in the GitHub repository (commit 39febd2ad",
        "plus `git am`).",
        "",
        "## Licences",
        "",
        "- Qwen3-8B and the Huihui abliterated model: Apache-2.0 (`LICENSE-Apache-2.0`).",
        "- E17 also contains weights interpolated from `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B`: MIT",
        "  (`LICENSE-MIT-DeepSeek`).",
        "- E13 lambda 0.5 and 1 contain weights from `Lego-X/SWE-Lego-Qwen3-8B`: Apache-2.0.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    STAGE.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, (what, lic) in VARIANTS.items():
        d = find(name)
        m = json.loads((d / "MANIFEST.json").read_text())
        dst = STAGE / name
        dst.mkdir(exist_ok=True)
        link = dst / "model.gguf"
        if not link.is_symlink():
            link.symlink_to(d / "model.gguf")
        (dst / "MANIFEST.json").write_text(scrub(m))
        rows.append({"name": name, "what": what, "licence": lic, "needs": needs(d / "model.gguf"),
                     "bytes": (d / "model.gguf").stat().st_size, "sha256": m["output_sha256"]})
    (STAGE / "README.md").write_text(card(rows))
    (STAGE / "LICENSE-Apache-2.0").write_text((ROOT / "checkpoints/e13/hf/Qwen__Qwen3-8B/LICENSE").read_text())
    (STAGE / "LICENSE-MIT-DeepSeek").write_text(
        (ROOT / "checkpoints/e13/hf/deepseek-ai__DeepSeek-R1-0528-Qwen3-8B/LICENSE").read_text())
    total = sum(r["bytes"] for r in rows)
    print(f"{len(rows)} variants staged in {STAGE}, {total / 1e9:.1f} GB")
    if args.dry_run:
        return 0

    from huggingface_hub import HfApi
    api = HfApi()
    api.create_repo(args.repo, repo_type="model", private=args.private, exist_ok=True)
    api.upload_large_folder(repo_id=args.repo, repo_type="model", folder_path=str(STAGE),
                            ignore_patterns=[".cache/**"], num_workers=1)
    # verification: every LFS file on the server must carry the manifest's sha256
    info = api.model_info(args.repo, files_metadata=True)
    remote = {s.rfilename: (s.lfs.sha256 if s.lfs else None) for s in info.siblings}
    bad = [r["name"] for r in rows if remote.get(f"{r['name']}/model.gguf") != r["sha256"]]
    for r in rows:
        print(f"{r['name']:32s} {'OK' if r['name'] not in bad else 'MISMATCH'}")
    print("all verified" if not bad else f"{len(bad)} files do not match")
    if not bad:  # the GitHub export links the weights from now on (scripts/export_public.py)
        (ROOT / "public/HF_REPO").write_text(args.repo + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
