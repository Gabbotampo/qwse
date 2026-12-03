"""Build docs/reproduce/ARTIFACTS.md: every model and large data file the project produced or downloaded, where it is
now (on this PC, in the T7 archive, deleted, or download-only), its sha256, and how to recreate it from the public
inputs plus what the repository holds.

Sources, all read-only:
  - ARCHIVE_THINKPAD.tsv            every item moved to the ThinkPad / T7 (original path, archive path, bytes)
  - <item>.ON_T7 / .ON_THINKPAD     pointer left in place of an archived file (file sha256)
  - models/**/MANIFEST.json         Phase 1-3 builds (weight_editor / make_*.py): parameters and output sha256
  - models/**/*.build.json          Phase 4-6 builds: parameters, inputs and output sha256
  - models/**/PROVENANCE.txt        downloaded checkpoints: repository, revision, sha256 as downloaded
  - models/**/*.sha256, prune.json  hashes and keep-lists of the converted / pruned files
  - docs/reproduce/inputs.tsv       the pinned public inputs (repository, revision, files)

  python scripts/reproduce/build_inventory.py        # rewrites docs/reproduce/ARTIFACTS.md
"""
from __future__ import annotations

import csv
import glob
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/reproduce/ARTIFACTS.md"
HOME = str(Path.home())
DATA = "$QWSE_DATA"


def rel(p: str) -> str:
    p = p.replace(str(ROOT) + "/", "")
    p = p.replace(DATA + "/QWSE/", "QWSE_DATA:QWSE/").replace(DATA + "/", "QWSE_DATA:")
    return p.replace(HOME + "/", "~/")


def sha_of_pointer(path: str) -> str | None:
    for ext in (".ON_T7", ".ON_THINKPAD"):
        f = Path(path + ext)
        if f.is_file():
            m = re.search(r"sha256 ([0-9a-f]{64})", f.read_text(errors="ignore"))
            if m:
                return m.group(1)
    return None


def sha_files(d: Path) -> dict[str, str]:
    out = {}
    for f in d.glob("*.sha256"):
        m = re.match(r"([0-9a-f]{64})", f.read_text(errors="ignore").strip())
        if m:
            out[f.name[: -len(".sha256")]] = m.group(1)
    for f in d.glob("sha256*.txt"):
        m = re.match(r"([0-9a-f]{64})", f.read_text(errors="ignore").strip())
        if m:
            out[f.name] = m.group(1)
    return out


# Phase 1-3 builders: folder name -> command (the queue scripts in scripts/run_*.sh hold the original invocations)
X = "models/experimental"
P13 = [
    (r"e0_roundtrip", "Phase 1 writer check, run interactively: weight_editor.gguf_writer.GGUFEditor(<original>).write(<out>) "
                      "with no edit; output sha256 = input"),
    (r"e0_nonuniform_ffn", "Phase 1 runtime check, run interactively: GGUFEditor with the ops listed in its MANIFEST.json "
                           "(keep_rows on blk.2 ffn_gate/up/down to 12032, ffn_down requantised); needs patch 0001"),
    (r"e5b_zero_dead_thr0\.1_random0", "python scripts/make_e5b_ablation.py --thr 0.1 --random-control 0"),
    (r"e5b_zero_dead_thr0\.1", "python scripts/make_e5b_ablation.py --thr 0.1"),
    (r"e5b_requant_ctrl", "python scripts/make_e5b_removal.py --control-requant-only"),
    (r"e5b_remove_dead_thr0\.1", "python scripts/make_e5b_removal.py"),
    (r"e5_zero_jako_specific_random0", "python scripts/make_e5_lang_ablation.py --random-control 0"),
    (r"e5_zero_jako_specific", "python scripts/make_e5_lang_ablation.py"),
    (r"e5c_e5b_plus_jako_off", "python scripts/make_e5c_combined.py"),
    (r"e3_e5b_drop1", "python scripts/make_e3_combined.py --n 1"),
    (r"e6_requant_ctrl", "python scripts/make_e6_prune.py --requant-only"),
    (r"e6_prune10_random0", "python scripts/make_e6_prune.py --frac 0.10 --random-control 0"),
    (r"e6_prune5_reason", "python scripts/make_e6_prune.py --frac 0.05 --importance reason (scripts/run_p2_e6r.sh)"),
    (r"e6_prune(\d+)$", "python scripts/make_e6_prune.py --frac 0.{0:0>2}"),
    (r"e6c_prune5_jako_off", f"python scripts/make_jako_off.py --base {X}/e6_prune5 --removed {X}/e5b_remove_dead_thr0.1/neurons.json "
                             f"{X}/e6_prune5/neurons.json --name e6c_prune5_jako_off"),
    (r"e10a_e6c_gateup_q3k", f"python scripts/make_e10_quant.py --base {X}/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix_v1.gguf "
                             "--name e10a_e6c_gateup_q3k --rule 'ffn_(gate|up)=q3_k' --keep-layers 0 1 35"),
    (r"e10b_e6c_ffn_q3k", f"python scripts/make_e10_quant.py --base {X}/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix_v1.gguf "
                          "--name e10b_e6c_ffn_q3k --rule 'ffn_(gate|up|down)=q3_k' --keep-layers 0 1 35"),
    (r"e12_refl_l28_a0\.5", "python scripts/make_e12_bake.py --layer 28 --alpha 0.5 (scripts/run_p2_e12b.sh)"),
    (r"e14_e6r_e12", f"python scripts/make_e12_bake.py --layer 28 --alpha 0.5 --base {X}/e6_prune5_reason/model.gguf --name e14_e6r_e12"),
]


def p13_recipe(name: str, man: dict) -> str:
    if man.get("experiment") == "E13" or name.startswith(("e13_", "e15", "e16_", "e17_")):
        donor = man.get("donor", "?")
        cmd = f"python scripts/make_e13_donor.py --donor {donor} --lam {man.get('lam')} --imatrix {man.get('imatrix')}"
        if man.get("remove_sources"):
            cmd += " --remove " + " ".join(rel(s) for s in man["remove_sources"])
        if man.get("bias"):
            b = man["bias"]
            cmd += f" --bias {b.get('layer', 28)}:{b.get('alpha', 0.5)}" if isinstance(b, dict) else f" --bias {b}"
        return cmd + f" --name {name}"
    for pat, cmd in P13:
        m = re.fullmatch(pat, name)
        if m:
            return cmd.format(*m.groups())
    return "see the experiment's queue script in scripts/run_*.sh"


def janas_note(d: Path) -> str:
    return " → `~/janas/bin/x86_64-linux/gguf2jns model.gguf model.jns` + `jns_check`" if (d / "gguf2jns.log").exists() else ""


def p46_recipe(d: Path, bj: dict) -> str:
    name = d.name
    if name == "t1a_l100":
        return "python analysis/phase4/t1_pipeline/t1_build.py T1a_lam1.0 (spec phase4/specs/t1a_spec_v2.json)" + janas_note(d)
    if name.startswith("swe_expo"):
        return "analysis/phase4/t1_pipeline (SWE-expo: donor delta ×1.5 on λ_abl 0.5, see PHASE4_T1A_RESULTS.md)" + janas_note(d)
    if name.startswith("swe_abl"):
        lay = bj.get("layers") or []
        lays = f" --layers {lay[0]}-{lay[-1]}" if lay and (lay[0] != 0 or lay[-1] != 39) else ""
        return f"python analysis/phase4/t1_pipeline/swe_abl_build.py models/phase4/t1/{name} --lam {bj.get('lam', 1.0)}{lays}" + janas_note(d)
    if name == "p6mpoa":
        return "python analysis/phase6/mpoa_build.py models/phase6/p6mpoa --lam 1.0"
    if name == "p6regmean":
        return "python analysis/phase6/regmean_build.py <E18 gguf> <E18 imatrix> <huihui gguf> <huihui imatrix> models/phase6/p6regmean" + janas_note(d)
    if name == "p6tauaw":
        return "python analysis/phase6/tauaw_build.py models/phase6/p6tauaw --aw-dir <AgentWorld BF16> --layers 30-39 --lam 0.5" + janas_note(d)
    if name in ("p6m1", "p6m2"):
        return f"bash analysis/phase6/mixed_build.sh {name[-1]} (llama-quantize with per-tensor types, imatrix of E18)" + janas_note(d)
    if name in ("r025", "r0125"):
        return (f"python analysis/phase5/reap_e18.py capture/select (keep-list {name}.json) then phase4/qwse_p4/gguf_prune.py "
                f"(models/phase5/{name}/prune.json)" + janas_note(d))
    return "see the phase's run script" + janas_note(d)


# Archived items that are not model builds with a manifest: downloads, intermediate data, run state.
FETCH_CK = "QWSE_HF_DIR=<dir> scripts/fetch_hf_checkpoint.sh"
FETCH_F = "scripts/fetch_hf_files.sh"
EXTRA = {
    "QWSE_DATA:QWSE/hf/Qwen__Qwen3-8B": ("2", f"{FETCH_CK} Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218", "public, Apache-2.0"),
    "QWSE_DATA:QWSE/local/checkpoints/e13": ("2", f"{FETCH_CK} for each repository of the E13-E17 series (Qwen/Qwen3-8B, "
                                                  "Lego-X/SWE-Lego-Qwen3-8B, deepseek-ai/DeepSeek-R1-0528-Qwen3-8B; revisions in inputs.tsv)", "public"),
    "checkpoints/e13/hf/nvidia__Nemotron-Cascade-8B": ("2", f"{FETCH_CK} nvidia/Nemotron-Cascade-8B 276a779fe0c1fe2d63a68fd573fec7b4b0a1907e "
                                                       "(shard sha256 in analysis/donors/E16_REPRODUCE.md)", "public, NVIDIA Open Model License"),
    "QWSE_DATA:QWSE/checkpoints/kld_base": ("1", "python benchmarks/harness/bench_nll.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf "
                                                 "--tag baseline --make-base   (reference logits of the original, per corpus of nll-v1)", "original GGUF + corpora"),
    "checkpoints/kld_base": ("1", "same as QWSE_DATA:QWSE/checkpoints/kld_base (later copy, + --set nll-heldout-v1 / nll-think-v1 with --make-base)", "original GGUF + corpora"),
    "models/working": ("1", "ollama pull huihui_ai/qwen3-abliterated:8b-v2, then copy blob sha256-6da140c19a36… (= models/original)", "Ollama registry"),
    "QWSE_DATA:QWSE/downloads/Qwen__Qwen3-0.6B-GGUF": ("3", f"{FETCH_F} Qwen/Qwen3-0.6B-GGUF 23749fefcc72300e3a2ad315e1317431b06b590a <dir> Qwen3-0.6B-Q8_0.gguf",
                                                       "draft model, sha256 9465e63a…"),
    "QWSE_DATA:QWSE/downloads/z-lab__Qwen3-8B-DFlash-b16": ("3", f"{FETCH_F} z-lab/Qwen3-8B-DFlash-b16 9b41424b7109f9c5413454f481b09a82b85333f4 <dir> "
                                                            "model.safetensors config.json", "MIT"),
    "QWSE_DATA:QWSE/downloads/Qwen__SAE-Res-Qwen3-8B-Base-W64K-L0_50": ("3", f"{FETCH_F} Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50 "
                                                                         "9b7d647127c303dd371e5dbd992236bd9799b171 <dir> (layers 12/20/28)", "SAE analysis"),
    "models/drafts/qwen3-8b-dflash-bf16.gguf": ("3", "python scripts/convert_dflash_numpy.py --src <DFlash download> --out models/drafts/qwen3-8b-dflash-bf16.gguf", "DFlash download"),
    "models/drafts/qwen3-8b-dflash-q4_k_m.gguf": ("3", "scripts/llama_tool.sh quantize models/drafts/qwen3-8b-dflash-bf16.gguf <out> Q4_K_M (scripts/run_p3_b5c.sh)", "bf16 above"),
    "models/drafts/qwen3-8b-dflash-q8_0.gguf": ("3", "scripts/llama_tool.sh quantize models/drafts/qwen3-8b-dflash-bf16.gguf <out> Q8_0 (scripts/run_p3_b5c.sh)", "bf16 above"),
    "QWSE_DATA:QWSE/local/models/candidates/huihui-qwen3.5-9b-abliterated": ("3", f"{FETCH_F} mradermacher/Huihui-Qwen3.5-9B-abliterated-i1-GGUF "
                                                                             "4cc15cd6f643e668e18902550f80e2274a212473 <dir> (i1-Q4_K_M, sha256 1b251677…)", "Apache-2.0"),
    "QWSE_DATA:QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B": ("4", "scripts/download_agentworld.sh (Qwen/Qwen-AgentWorld-35B-A3B@60d2b0434a53d2e62a7c00a489586815d94ebffb, "
                                                        "35 files checked against analysis/phase4/t0b_agentworld_files.json)", "public; 69.3 GB"),
    "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf": (
        "4", f"{FETCH_F} mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF 860d616938187b0a7fb2dfcb24d07911b6364904 <dir> "
             "Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf", "the Phase 4 base"),
    "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns": ("4", "~/janas/bin/x86_64-linux/gguf2jns <base GGUF above> model.jns (Janas 71f65ea), jns_check", "base GGUF"),
    "QWSE_DATA:coder": ("5", f"{FETCH_F} mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF 1fa96afc8a651d0ec8fa85087caa753cd0ab9556 "
                             "<dir> Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated.i1-Q4_K_M.gguf (sha256 bf6c1462…), then gguf2jns: the owner's "
                             "local coding model (pi-janas coder), docs/reproduce/provenance/coder", "public"),
    "QWSE_DATA:phase5/Logics-SWE-Qwen3.6-35B-A3B.i1-Q4_K_M.gguf": ("4", "mradermacher/Logics-SWE-Qwen3.6-35B-A3B-i1-GGUF@5779ad17eea09943197ff85208f7efc2a90ada0f "
                                                                       "i1-Q4_K_M (sha256 ae1a7273… as downloaded); then python analysis/phase5/gguf_header.py "
                                                                       "block_count 41->40, nextn_predict_layers 1->0 (sha256 461b9bdd…)", "E18 donor GGUF"),
    "QWSE_DATA:phase5/e18/model.gguf": ("4", "E18 = models/phase4/t1/swe_abl_l050/model.gguf (same file, sha256 c0314ff2…): "
                                             "python analysis/phase4/t1_pipeline/swe_abl_build.py <out> --lam 0.5", "final model"),
    "QWSE_DATA:phase5/mtp": ("5", "Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7, the 19 mtp.* tensors of shards 25-26 "
                                  "(QWSE_DATA/phase5/mtp/fetch_mtp.py), then unfuse_mtp.py", "Apache-2.0"),
    "QWSE_DATA:phase5/capture": ("5", "python analysis/phase5/reap_e18.py capture <E18 gguf, header 41/1> <dir>   (calib-v1 corpora)", "E18 + calib-v1"),
    "QWSE_DATA:phase5/partb": ("5", "python analysis/phase5/lang_reap.py capture <E18 gguf> <dir>   (calib-lang-v1, FROZEN_phase5-partb)", "E18 + calib-lang-v1"),
    "QWSE_DATA:phase5/r025/model.gguf": ("5", "analysis/phase5/run_phase5.sh: reap_e18.py select, then gguf_prune with models/phase5/r025/prune.json", "E18 + capture"),
    "QWSE_DATA:phase5/r0125/model.gguf": ("5", "analysis/phase5/run_phase5.sh: reap_e18.py select, then gguf_prune with models/phase5/r0125/prune.json", "E18 + capture"),
    "QWSE_DATA:phase6/regmean/huihui.gguf": ("6", "the Phase 4 base GGUF (mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF@860d6169 i1-Q4_K_M) "
                                                  "with header toggled for llama.cpp (analysis/phase5/gguf_header.py)", "Phase 4 base"),
    "QWSE_DATA:phase6/regmean": ("6", "llama-imatrix of the base and of E18 on calib-v1 (analysis/phase6/run_phase6.sh), inputs of regmean_build.py", "base, E18"),
    "~/QWSE_phase4_state/xarch_captures": ("4", "llama-qwse-moe captures of Qwen3.6 (S) and Qwen3-Coder-Next (T) on the same tokens, for the "
                                                "cross-architecture linear fit (analysis/phase4 xarch scripts, PHASE4_T1A_RESULTS.md)", "both GGUFs"),
    "~/QWSE_phase4_state/runs-rr1": ("4", "private per-run state of the RR1 baselines (scripts/run_rr1_regression.sh); results are in results/rr1_*", "run state only"),
    "~/QWSE_phase4_state/convert-venv.tar.zst": ("4", "python3 -m venv convert-venv && convert-venv/bin/pip install -r requirements-convert.lock.txt", "Python env"),
    "~/QWSE_phase4_state/convert-venv.requirements.txt": ("4", "= requirements-convert.lock.txt in the repository", ""),
}


def main() -> None:
    rows: dict[str, dict] = {}

    def row(key: str, **kw):
        r = rows.setdefault(key, {"artifact": key, "phase": "", "status": "", "sha256": "", "bytes": "", "recipe": "", "inputs": ""})
        for k, v in kw.items():
            if v and not r.get(k):
                r[k] = v
        return r

    # 1. archived items; a variant archived from the external SSD is the same file as models/experimental/<name>
    for a in csv.DictReader(open(ROOT / "ARCHIVE_THINKPAD.tsv"), delimiter="\t"):
        p = a["original_path"]
        key = rel(p)
        m = re.search(r"models[_/]experimental/([^/]+)/model\.gguf$", p)
        if m and (ROOT / "models/experimental" / m.group(1)).is_dir():
            key = f"models/experimental/{m.group(1)}/model.gguf"
        where = "T7" if a["thinkpad_path"].startswith("T7:") else "ThinkPad"
        r = row(key, status=f"archived ({where}) {a['moved_at'][:10]}", bytes=a["bytes"], sha256=sha_of_pointer(p) or "")
        if key in EXTRA:
            ph, rec, ins = EXTRA[key]
            row(key, phase=ph, recipe=rec, inputs=ins)

    # 2. model folders with manifests (Phase 1-3)
    for mf in sorted(glob.glob(str(ROOT / "models/*/*/MANIFEST.json"))):
        d = Path(mf).parent
        man = json.loads(Path(mf).read_text())
        key = rel(str(d / "model.gguf"))
        st = "on this PC" if (d / "model.gguf").is_file() else ("" if key in rows else "deleted (recipe only)")
        inputs = man.get("I") or man.get("source") or man.get("base") or ""
        row(key, phase="1" if d.name.startswith("e0_") else "2–3", status=st, sha256=man.get("output_sha256", ""),
            bytes=str(man.get("file_bytes") or ""), recipe=p13_recipe(d.name, man), inputs=rel(str(inputs)))

    # 3. Phase 4-6 build manifests
    for bf in sorted(glob.glob(str(ROOT / "models/phase*/**/*.build.json"), recursive=True)):
        d = Path(bf).parent
        bj = json.loads(Path(bf).read_text())
        ph = re.search(r"models/phase(\d)", bf).group(1)
        key = rel(str(d / "model.gguf"))
        st = "on this PC" if (d / "model.gguf").is_file() else ("" if key in rows else "deleted (recipe only)")
        ins = []
        for k in ("swe_repo", "swe_revision", "donor_gguf_sha256", "imatrix_sha256", "direction_sha256"):
            if bj.get(k):
                ins.append(f"{k}={str(bj[k])[:16]}")
        row(key, phase=ph, status=st, sha256=bj.get("output_sha256", ""), bytes=str(bj.get("output_bytes") or ""),
            recipe=p46_recipe(d, bj), inputs=" ".join(ins))
        shas = sha_files(d)
        if "model.jns" in shas:
            row(rel(str(d / "model.jns")), phase=ph, sha256=shas["model.jns"],
                status="on this PC" if (d / "model.jns").is_file() else ("deleted (recipe only)" if rel(str(d / "model.jns")) not in rows else ""),
                recipe=f"gguf2jns of {rel(str(d / 'model.gguf'))} (Janas 71f65ea), then jns_check")

    # 4. other phase 4-6 folders (pruned / mixed / converted), and downloaded candidates
    for d in sorted({Path(p).parent for p in glob.glob(str(ROOT / "models/phase*/**/*"), recursive=True) if Path(p).is_file()}):
        shas = sha_files(d)
        ph = re.search(r"models/phase(\d)", str(d))
        ph = ph.group(1) if ph else ""
        for fname, sha in shas.items():
            if not fname.endswith((".gguf", ".jns")):
                continue
            key = rel(str(d / fname))
            if key in rows and rows[key]["recipe"]:
                rows[key]["sha256"] = rows[key]["sha256"] or sha
                continue
            st = "on this PC" if (d / fname).is_file() else ("" if key in rows else "deleted (recipe only)")
            rec = p46_recipe(d, {}) if fname == "model.gguf" else (
                f"gguf2jns of model.gguf (Janas 71f65ea)" if fname == "model.jns" else
                "Phase 5 D1: unfuse_mtp.py + Janas hf2jns_mtp on Qwen/Qwen3.6-35B-A3B@345d467b mtp.* (PHASE5_RESULTS.md)")
            row(key, phase=ph, status=st, sha256=sha, recipe=rec)
    for d in sorted(Path(p).parent for p in glob.glob(str(ROOT / "models/candidates/*/PROVENANCE.txt"))):
        prov = (d / "PROVENANCE.txt").read_text(errors="ignore").strip().splitlines()
        src = prov[0][:150] if prov else ""
        for fname, sha in sha_files(d).items():
            key = rel(str(d / fname.replace("sha256.patched.txt", "model.gguf").replace("sha256.txt", "model.gguf")))
            if fname == "model.jns":
                row(rel(str(d / "model.jns")), phase="4", sha256=sha, recipe="gguf2jns of the downloaded GGUF (Janas 71f65ea)",
                    status="on this PC" if (d / "model.jns").is_file() else ("" if rel(str(d / "model.jns")) in rows else "deleted (recipe only)"))
        row(rel(str(d)) + "/ (download)", phase="4", status="download", recipe="download: " + src,
            inputs="PROVENANCE.txt")

    # a file kept in Ollama's blob store is on this PC under its sha256 (the 8B final models)
    for r in rows.values():
        if r["sha256"] and Path(f"/home/ollama-models/blobs/sha256-{r['sha256']}").is_file() and "Ollama" not in r["status"]:
            r["status"] = (r["status"] + "; " if r["status"] else "") + "on this PC in Ollama"

    # write
    order = sorted(rows.values(), key=lambda r: (r["phase"] or "9", r["artifact"]))
    lines = [
        "# Artifacts: where each file is and how to recreate it",
        "",
        "Generated by `scripts/reproduce/build_inventory.py` from the archive index, the pointers left in place of archived",
        "files and the build manifests kept beside every model. **Do not edit by hand.** The commands are run from the",
        "repository root after `source scripts/env.sh`; the inputs are in [inputs.tsv](inputs.tsv) and the general setup",
        "in [../REPRODUCIBILITY.md](../REPRODUCIBILITY.md). A rebuilt file is checked with `sha256sum` against the column",
        "below (the builds are deterministic: E16, E17 and E18 were rebuilt byte for byte; see the determinism section).",
        "",
        "Status: *on this PC*; *archived (T7/ThinkPad)* = moved off the PC with a verified sha256 (ARCHIVE_THINKPAD.tsv);",
        "*deleted (recipe only)* = removed after its measurement, recreated from the recipe; *download* = a public file.",
        "",
        "| phase | artifact | status | bytes | sha256 | how to recreate | inputs |",
        "|---|---|---|---:|---|---|---|",
    ]
    for r in order:
        sha = f"`{r['sha256'][:16]}…`" if r["sha256"] else ""
        rec = r["recipe"].replace("|", "\\|")
        lines.append(f"| {r['phase']} | `{r['artifact']}` | {r['status']} | {r['bytes']} | {sha} | `{rec}` | {r['inputs'].replace('|', '/')} |"
                     if rec else f"| {r['phase']} | `{r['artifact']}` | {r['status']} | {r['bytes']} | {sha} | see REPRODUCIBILITY.md | {r['inputs']} |")
    lines += ["", f"{len(order)} artifacts.", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(order)} artifacts")


if __name__ == "__main__":
    main()
