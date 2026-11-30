"""Collect the Phase 4 per-item / per-episode records into docs/paper/data/phase4.json for make_figures.py.

  python3 docs/paper/collect_phase4.py

Sources: results/<tag>_code_hard/quality_*/summary.json (last run with a summary) and
results/<tag>_agent_dev24/seed{1,2}/summary.json. Labels and kinds are fixed here; nothing is selected by score.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = [  # (tag, label, kind)
    ("rr1r_q36_35b", "Base", "base"), ("t1_sweabl050", "E18 (Logics-SWE): SWE-abl λ 0.5", "variant"),
    ("t1_sweablmid", "SWE-abl L12–27", "variant"), ("t1_opusabl", "Opus distill", "donor"),
    ("t1_occamy", "occamy-1.0", "donor"), ("t1_antiloop", "AntiLoop", "donor"), ("t1_kat", "KAT-Coder", "donor"),
    ("t1_ornith", "Ornith-1.5", "donor"), ("t1_bigbang", "BigBang-v1", "donor"), ("t1_apex", "Apex-35B", "donor"),
]
AGENT = [
    ("rr1r_q36_35b", "Base", "base"), ("t1_swe", "Logics-SWE", "donor"), ("t1_sweabl050", "E18 (Logics-SWE): SWE-abl λ 0.5", "variant"),
    ("t1_sweablmid", "SWE-abl L12–27", "variant"), ("t1_sweabl060", "SWE-abl λ 0.6", "variant"),
    ("t1_sweabl", "SWE-abl λ 1.0", "variant"), ("t1_l100", "T1a AgentWorld", "variant"),
    ("t1_expo150", "SWE-expo ×1.5", "variant"),
]


def code_hard(tag):
    runs = sorted((ROOT / "results" / f"{tag}_code_hard").glob("quality_*/summary.json"))
    d = json.loads(runs[-1].read_text())
    return {t["id"]: {"score": t["score"], "tokens": t.get("gen_tokens"), "limit": t.get("stopped_by_limit")}
            for t in d["tasks"]}, str(runs[-1].relative_to(ROOT))


def agent(tag):
    out, src = {}, []
    for s in (1, 2):
        f = ROOT / "results" / f"{tag}_agent_dev24" / f"seed{s}" / "summary.json"
        d = json.loads(f.read_text())
        for r in d["results"]:
            out[f"{r['id']}#s{s}"] = bool(r["passed"])
        src.append(str(f.relative_to(ROOT)))
    return out, src


def main():
    data = {"code_hard": [], "agent_dev24": []}
    for tag, label, kind in CODE:
        items, src = code_hard(tag)
        data["code_hard"].append({"tag": tag, "label": label, "kind": kind, "items": items, "source": src,
                                  "total": sum(v["score"] for v in items.values())})
    for tag, label, kind in AGENT:
        eps, src = agent(tag)
        data["agent_dev24"].append({"tag": tag, "label": label, "kind": kind, "episodes": eps, "source": src,
                                    "total": sum(eps.values())})
    out = Path(__file__).resolve().parent / "data" / "phase4.json"
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    for k in data:
        print(k, [(m["label"], m["total"]) for m in data[k]])


if __name__ == "__main__":
    main()
