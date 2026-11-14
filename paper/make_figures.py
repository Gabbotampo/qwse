"""Figures of the QWSE paper as static SVG (no third-party packages). Rerun after new results:

  python3 docs/paper/make_figures.py        # writes docs/paper/figures/*.svg

Every number below is copied from a measured result; the source file is given next to it (results/... or the
section of claude.md that summarises it). Values still being measured are marked None and drawn as "pending".
Palette: the validated reference categorical palette (slots blue / orange / aqua / yellow, light mode), text in
ink tokens, direct value labels on every mark (relief rule: aqua is < 3:1 on the light surface).
"""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent / "figures"
SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e6e5e1"
S = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]          # categorical slots 1..4, fixed order
NEUTRAL = "#a8a7a2"                                         # baseline / original model
FONT = "font-family='Inter, system-ui, -apple-system, Segoe UI, sans-serif'"

# ----------------------------------------------------------------------------------------------- data (with sources)
QUALITY = {  # Phase 1-2, claude.md P2-7 / P2-8, docs/PHASE2_STATUS.md
    "models": ["Original", "λ0 rebuild", "E15a", "E15b", "E16"],
    "coding-v1 thinking (of 32)": [20, None, 20, 21, 22],
    "coding-v2 total (of 96)": [55, None, None, 48, 57],
    "HumanEval held-out (of 123)": [101, 104, 103, 102, 105],
}
PRUNING = [  # Phase 2 E5b/E6/E10: (label, % bytes removed, KLD on code, tok/s gain %), docs/PHASE2_STATUS.md archive table
    ("E5b", 3.2, 0.010, 3.3), ("E6c", 5.7, 0.055, 5.4), ("E6 10 %", 8.3, 0.077, 8.6),
    ("E6 20 %", 14.7, 0.165, 16.0), ("E10a", 13.9, 0.109, 8.0), ("E10b", 16.2, 0.126, 8.4),
]
FA = {  # Phase 3 B2, results/p3_speed/b2/*.jsonl, llama-bench tg128, E16, KV q8_0
    "depth": [0, 4096, 16384, 32000],
    "Stock llama.cpp": [7.20, 5.55, 3.05, 2.13],
    "FA patch (8 WG/CU)": [7.43, 6.62, 4.85, 3.54],
}
SPEC = {  # Phase 3 B5e, results/p3_speed/b5e_combo/summary.json, ctx 8k, tok/s
    "workloads": ["File rewrite", "New code", "Thinking", "Explanation"],
    "No speculation": [6.80, 7.21, 7.14, 6.87],
    "n-gram": [31.50, 13.96, 7.38, 7.11],
    "Draft Qwen3-0.6B": [10.11, 11.18, 8.77, 7.46],
    "n-gram + draft": [26.75, 17.45, 8.78, 7.44],
}
BATCH = {  # Phase 3 B1, results/p3_speed/b1/batch.jsonl: cost of verifying k tokens relative to k = 1
    "k": [1, 2, 3, 4, 6, 8, 12, 16],
    "cost": [1.00, 1.11, 1.31, 1.62, 2.77, 3.48, 3.83, 3.86],
}
AGENT = {  # Phase 3 F, results/agent_compare_agent_e16_agent_orig.md (seed 1)
    "models": ["Original", "E16"],
    "Tasks solved (of 12)": [0, 4],
    "Generated tokens (k)": [70.2, 57.1],
    "Wall time (h)": [3.21, 2.59],
}
E17 = {  # Phase 3 E17 DEV, results/<tag>/nll_*/summary.json: perplexity change vs the original model (%)
    "corpora": ["Python", "C++", "Rust", "Italian docs", "Italian UI", "Chinese UI"],
    "original": [3.586, 3.022, 2.474, 5.031, 7.064, 14.748],
    "E16 (Nemotron λ 0.15)": [3.362, 2.870, 2.423, 4.996, 6.998, 14.592],
    "E17 λ 0.15 (DeepSeek)": [3.311, 2.848, 2.412, 4.866, 6.882, 13.974],
    "E17 λ 0.3 (DeepSeek)": [3.140, 2.775, 2.395, 4.806, 6.881, 13.835],
}


ROOT = Path(__file__).resolve().parents[2]
HUMANEVAL_OURS = {  # full HumanEval (164) = DEV 41 + HELD-OUT 123, greedy, no thinking, our harness (claude.md P2-2, E13b, P2-8)
    "Original (Q4_K_M as distributed)": (31 + 101) / 164 * 100,
    "λ0 rebuild (BF16 + imatrix)": (36 + 104) / 164 * 100,
    "E16 (this work)": (36 + 105) / 164 * 100,
}
EVALPLUS_PICK = ["GPT-4-Turbo (April 2024)", "Claude Sonnet 3.5 (June 2024)", "CodeQwen1.5-7B-Chat", "OpenCoder-8B-Instruct",
                 "GPT-3.5-Turbo (Nov 2023)", "DeepSeek-Coder-6.7B-instruct", "Llama3.1-8B-instruct", "codegemma-7b-it",
                 "Mistral-7B-Instruct-v0.2"]
BYTES_PER_TOKEN = [("ffn_down (Q4_K/Q6_K)", 1252.8), ("ffn_gate (Q4_K)", 1019.2), ("ffn_up (Q4_K)", 1019.2),
                   ("output (Q6_K)", 510.5), ("attn_output (Q4_K)", 339.7), ("attn_q (Q4_K)", 339.7),
                   ("attn_v (Q4_K/Q6_K)", 104.4), ("attn_k (Q4_K)", 84.9)]   # MB read per generated token, E16 GGUF
JAKO = {  # held-out man pages (nll-heldout-v1), PPL original -> E6c (ja/ko neurons off), claude.md E6c
    "languages": ["Japanese", "Korean", "Chinese"], "original": [5.27, 5.92, 6.43], "ja/ko neurons off": [18.3, 49.1, 6.74]}
THINK = [  # coding-v1 thinking, seeds 1-2, 8192 tokens: (model, passed of 32, mean tokens per answer), claude.md P2-4/P2-7/P2-8
    ("Original", 20, 3395), ("E15a (λ0 + E12)", 20, 2700), ("E15b (+ pruning)", 21, 2110),
    ("E16 λ 0.15", 22, 2726), ("E16 λ 0.3", 20, 880)]

# ----------------------------------------------------------------------------------------------- SVG helpers
def svg(w: int, h: int, body: list[str], title: str, desc: str) -> str:
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' role='img' {FONT}>"
            f"<title>{esc(title)}</title><desc>{esc(desc)}</desc>"
            f"<rect width='{w}' height='{h}' fill='{SURFACE}'/>" + "".join(body) + "</svg>")


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=12, color=INK2, anchor="start", weight=400):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{color}' text-anchor='{anchor}' font-weight='{weight}'>{esc(s)}</text>"


def hbar(x, y, w, h, color):
    """Horizontal bar anchored on the left, 4 px rounded data end on the right."""
    r = min(4, h / 2, max(w, 0) / 2)
    if w <= 0:
        return ""
    return (f"<path d='M{x:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r:.1f} a{r},{r} 0 0 1 -{r},{r} "
            f"h-{w - r:.1f} z' fill='{color}'/>")


def vbar(x, y0, w, h, color):
    """Vertical bar anchored on the baseline y0, 4 px rounded data end on top."""
    r = min(4, w / 2, max(h, 0) / 2)
    if h <= 0:
        return ""
    return (f"<path d='M{x:.1f},{y0:.1f} v-{h - r:.1f} a{r},{r} 0 0 1 {r},-{r} h{w - 2 * r:.1f} a{r},{r} 0 0 1 {r},{r} "
            f"v{h - r:.1f} z' fill='{color}'/>")


def legend(x, y, items):
    out, cx = [], x
    for label, color in items:
        out.append(f"<rect x='{cx}' y='{y - 9}' width='10' height='10' rx='2' fill='{color}'/>")
        out.append(text(cx + 15, y, label, 12, INK2))
        cx += 22 + 7.2 * len(label)
    return out


# ----------------------------------------------------------------------------------------------- figures
def fig_quality():
    models = QUALITY["models"]
    panels = [k for k in QUALITY if k != "models"]
    W, ph, top = 900, 170, 64
    body = [text(24, 30, "Phase 2: quality of the candidates (higher is better)", 16, INK, weight=600),
            text(24, 50, "Same tests and seeds for every model; E16 = Qwen3-8B + 0.15 × Nemotron-Cascade, abliterated, Q4_K_M", 12, INK2)]
    pw = (W - 48) / len(panels)
    for i, p in enumerate(panels):
        x0 = 24 + i * pw
        vals = QUALITY[p]
        vmax = max(v for v in vals if v is not None)
        body.append(text(x0, top + 6, p, 13, INK, weight=600))
        for j, (m, v) in enumerate(zip(models, vals)):
            y = top + 22 + j * 28
            body.append(text(x0 + 82, y + 13, m, 12, INK2, "end"))
            if v is None:
                body.append(text(x0 + 90, y + 13, "not measured", 11, MUTED))
                continue
            bw = (pw - 150) * v / vmax
            color = S[0] if m == "E16" else (NEUTRAL if m == "Original" else "#9dbfe8")
            body.append(hbar(x0 + 90, y + 2, bw, 16, color))
            body.append(text(x0 + 96 + bw, y + 14, str(v), 12, INK, weight=600 if m == "E16" else 400))
    h = top + 22 + len(models) * 28 + 20
    return svg(W, h, body, "Phase 2 quality", "Coding-v1 thinking, coding-v2 and HumanEval held-out for the original, intermediate candidates and E16")


def fig_fa():
    W, H, L, R, T, B = 760, 380, 70, 190, 64, 56
    xs, ys = FA["depth"], 8.8
    def px(i): return L + i * (W - L - R) / (len(xs) - 1)
    def py(v): return H - B - v / ys * (H - T - B)
    body = [text(24, 30, "Generation speed vs context length (iGPU Vega 7 CU, E16 Q4_K_M)", 16, INK, weight=600),
            text(24, 50, "llama-bench tg128, KV cache q8_0; tokens per second", 12, INK2)]
    for g in range(0, 9, 2):
        body.append(f"<line x1='{L}' x2='{W - R}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}' stroke-width='1'/>")
        body.append(text(L - 8, py(g) + 4, str(g), 11, MUTED, "end"))
    for i, d in enumerate(xs):
        body.append(text(px(i), H - B + 20, f"{d // 1000}k" if d else "0", 11, MUTED, "middle"))
    body.append(text((L + W - R) / 2, H - 14, "context already in the KV cache (tokens)", 12, INK2, "middle"))
    for k, (name, color) in enumerate((("Stock llama.cpp", NEUTRAL), ("FA patch (8 WG/CU)", S[0]))):
        pts = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(FA[name]))
        body.append(f"<polyline points='{pts}' fill='none' stroke='{color}' stroke-width='2' stroke-linejoin='round'/>")
        for i, v in enumerate(FA[name]):
            body.append(f"<circle cx='{px(i):.1f}' cy='{py(v):.1f}' r='4.5' fill='{color}' stroke='{SURFACE}' stroke-width='2'/>")
            if i in (0, len(xs) - 1) or k == 1:
                body.append(text(px(i), py(v) - 10 if k == 1 else py(v) + 20, f"{v:.2f}", 11, INK, "middle"))
        body.append(text(W - R + 12, py(FA[name][-1]) + 4, name, 12, INK, weight=600 if k else 400))
    body.append(text(W - R + 12, py(FA["FA patch (8 WG/CU)"][-1]) + 20, "+66 % at 32k", 12, S[0], weight=600))
    return svg(W, H, body, "FA split-k patch", "Token generation speed against context depth, stock versus patched flash attention")


def fig_spec():
    W, H, L, T, B = 900, 400, 60, 90, 60
    wl, methods = SPEC["workloads"], [k for k in SPEC if k != "workloads"]
    colors = [NEUTRAL, S[0], S[1], S[2]]
    vmax = 35
    def py(v): return H - B - v / vmax * (H - T - B)
    body = [text(24, 30, "Speculative decoding by workload (lossless verification by the target model)", 16, INK, weight=600),
            text(24, 50, "E16 Q4_K_M, context 8k, greedy; tokens per second", 12, INK2)]
    body += legend(24, 74, list(zip(methods, colors)))
    for g in range(0, 36, 10):
        body.append(f"<line x1='{L}' x2='{W - 20}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}'/>")
        body.append(text(L - 8, py(g) + 4, str(g), 11, MUTED, "end"))
    gw = (W - L - 20) / len(wl)
    bw = (gw - 40) / len(methods) - 2
    for i, w in enumerate(wl):
        x0 = L + i * gw + 20
        for j, m in enumerate(methods):
            v = SPEC[m][i]
            x = x0 + j * (bw + 2)
            body.append(vbar(x, H - B, bw, H - B - py(v), colors[j]))
            body.append(text(x + bw / 2, py(v) - 5, f"{v:.1f}", 10, INK, "middle"))
        body.append(text(x0 + (len(methods) * (bw + 2)) / 2, H - B + 20, w, 12, INK2, "middle"))
    return svg(W, H, body, "Speculative decoding", "Throughput per workload for no speculation, n-gram, draft model and their combination")


def fig_batch():
    W, H, L, R, T, B = 640, 340, 60, 30, 64, 52
    ks, cs = BATCH["k"], BATCH["cost"]
    def px(k): return L + (k - 1) / 15 * (W - L - R)
    def py(v): return H - B - v / 4.2 * (H - T - B)
    body = [text(24, 30, "Cost of verifying k tokens in one batch (relative to one token)", 16, INK, weight=600),
            text(24, 50, "Vulkan, Vega 7 CU; the ceiling of speculative decoding on this GPU", 12, INK2)]
    for g in range(0, 5):
        body.append(f"<line x1='{L}' x2='{W - R}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}'/>")
        body.append(text(L - 8, py(g) + 4, f"{g}×", 11, MUTED, "end"))
    pts = " ".join(f"{px(k):.1f},{py(c):.1f}" for k, c in zip(ks, cs))
    body.append(f"<polyline points='{pts}' fill='none' stroke='{S[0]}' stroke-width='2'/>")
    ideal = f"{px(1):.1f},{py(1):.1f} {px(4):.1f},{py(4):.1f}"
    body.append(f"<polyline points='{ideal}' fill='none' stroke='{MUTED}' stroke-width='1.5' stroke-dasharray='4 4'/>")
    body.append(text(px(4.3), py(4.0) + 4, "k× (no batching gain)", 11, MUTED))
    for k, c in zip(ks, cs):
        body.append(f"<circle cx='{px(k):.1f}' cy='{py(c):.1f}' r='4.5' fill='{S[0]}' stroke='{SURFACE}' stroke-width='2'/>")
        body.append(text(px(k), py(c) - 10, f"{c:.2f}", 10, INK, "middle"))
        body.append(text(px(k), H - B + 18, str(k), 11, MUTED, "middle"))
    body.append(text((L + W - R) / 2, H - 12, "tokens verified together (k)", 12, INK2, "middle"))
    return svg(W, H, body, "Batch verification cost", "Relative cost of a batch of k tokens versus a single token")


def fig_pruning():
    W, H, L, R, T, B = 760, 380, 70, 40, 64, 56
    def px(v): return L + v / 21 * (W - L - R)
    def py(v): return H - B - v / 0.18 * (H - T - B)
    body = [text(24, 30, "Phase 2: removing weights costs fidelity almost linearly", 16, INK, weight=600),
            text(24, 50, "KL divergence vs the original on code (lower is better) against bytes removed", 12, INK2)]
    for g in (0, 0.05, 0.10, 0.15):
        body.append(f"<line x1='{L}' x2='{W - R}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}'/>")
        body.append(text(L - 8, py(g) + 4, f"{g:.2f}", 11, MUTED, "end"))
    for g in (0, 5, 10, 15):
        body.append(text(px(g), H - B + 18, f"{g} %", 11, MUTED, "middle"))
    body.append(text((L + W - R) / 2, H - 12, "file size reduction", 12, INK2, "middle"))
    for label, b, kld, gain in PRUNING:
        color = S[1] if label.startswith("E10") else S[0]
        body.append(f"<circle cx='{px(b):.1f}' cy='{py(kld):.1f}' r='5.5' fill='{color}' stroke='{SURFACE}' stroke-width='2'/>")
        body.append(text(px(b) + 9, py(kld) + 4, f"{label} (+{gain:.0f} % tok/s)", 11, INK))
    body += legend(L + 10, T + 8, [("neuron removal (E5b/E6)", S[0]), ("Q3_K quantisation (E10)", S[1])])
    return svg(W, H, body, "Pruning trade-off", "KL divergence against bytes removed for the Phase 2 pruning and quantisation variants")


def fig_agent():
    keys = [k for k in AGENT if k != "models"]
    W, top, rowh = 900, 82, 26
    body = [text(24, 30, "Coding agent benchmark agent-v1 (12 unseen repositories, seed 1)", 16, INK, weight=600),
            text(24, 50, "Same harness, tools, limits and seeds; correctness checked on the repository with hidden tests", 12, INK2)]
    pw = (W - 48) / len(keys)
    for i, k in enumerate(keys):
        x0 = 24 + i * pw
        vals = AGENT[k]
        vmax = max(vals) or 1
        body.append(text(x0, top, k, 13, INK, weight=600))
        for j, (m, v) in enumerate(zip(AGENT["models"], vals)):
            y = top + 14 + j * rowh
            body.append(text(x0 + 62, y + 13, m, 12, INK2, "end"))
            bw = max(2, (pw - 130) * v / vmax)
            body.append(hbar(x0 + 70, y + 2, bw, 16, S[0] if m == "E16" else NEUTRAL))
            body.append(text(x0 + 76 + bw, y + 14, f"{v:g}", 12, INK, weight=600 if m == "E16" else 400))
    return svg(W, top + 14 + 2 * rowh + 24, body, "Agent benchmark", "Tasks solved, tokens and wall time of E16 and the original on agent-v1")


def fig_e17():
    cor = E17["corpora"]
    series = [k for k in E17 if k not in ("corpora", "original")]
    colors = [S[1], S[0], S[2]]
    W, H, L, T, B = 900, 400, 64, 96, 60
    vals = {s: [100 * (v / o - 1) for v, o in zip(E17[s], E17["original"])] for s in series}
    vmin = -14
    def py(v): return T + (v - 0) / vmin * (H - T - B)
    body = [text(24, 30, "Perplexity change vs the original model (negative = better)", 16, INK, weight=600),
            text(24, 50, "nll-v1 corpora, teacher forcing, 8 × 1024 tokens each; E17 = permissive (MIT) donor", 12, INK2)]
    body += legend(24, 78, list(zip(series, colors)))
    for g in range(0, -15, -4):
        body.append(f"<line x1='{L}' x2='{W - 20}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}'/>")
        body.append(text(L - 8, py(g) + 4, f"{g} %", 11, MUTED, "end"))
    gw = (W - L - 20) / len(cor)
    bw = (gw - 30) / len(series) - 2
    for i, c in enumerate(cor):
        x0 = L + i * gw + 15
        for j, s in enumerate(series):
            v = vals[s][i]
            x = x0 + j * (bw + 2)
            hgt = py(v) - py(0)
            r = min(4, bw / 2, hgt / 2)
            body.append(f"<path d='M{x:.1f},{py(0):.1f} v{hgt - r:.1f} a{r},{r} 0 0 0 {r},{r} h{bw - 2 * r:.1f} a{r},{r} 0 0 0 {r},-{r} v-{hgt - r:.1f} z' fill='{colors[j]}'/>")
            body.append(text(x + bw / 2, py(v) + 13, f"{v:.1f}", 9.5, INK, "middle"))
        body.append(text(x0 + len(series) * (bw + 2) / 2, H - B + 34, c, 12, INK2, "middle"))
    return svg(W, H, body, "E17 perplexity", "Perplexity change of E16 and E17 versus the original on six corpora")


def hbars(title, sub, rows, unit="", vmax=None, highlight=lambda name: False, fmt="{:.1f}", label_w=250, note=None):
    W, rowh, top = 900, 24, 70
    vmax = vmax or max(v for _, v in rows)
    body = [text(24, 30, title, 16, INK, weight=600), text(24, 50, sub, 12, INK2)]
    for i, (name, v) in enumerate(rows):
        y = top + i * rowh
        hl = highlight(name)
        body.append(text(24 + label_w - 8, y + 13, name, 12, INK if hl else INK2, "end", 600 if hl else 400))
        bw = (W - label_w - 110) * v / vmax
        body.append(hbar(24 + label_w, y + 2, bw, 16, S[0] if hl else NEUTRAL))
        body.append(text(30 + label_w + bw, y + 14, fmt.format(v) + unit, 12, INK, weight=600 if hl else 400))
    h = top + len(rows) * rowh + (36 if note else 16)
    if note:
        body.append(text(24, h - 14, note, 11, MUTED))
    return svg(W, h, body, title, sub)


def fig_humaneval():
    import json
    ev = json.loads((ROOT / "analysis/external/evalplus_results.json").read_text())
    rows = [(k, ev[k]["pass@1"]["humaneval"]) for k in EVALPLUS_PICK if k in ev]
    rows += list(HUMANEVAL_OURS.items())
    rows.sort(key=lambda r: -r[1])
    return hbars("HumanEval pass@1 (164 problems, greedy): this work vs published results",
                 "External values: EvalPlus leaderboard (base tests). Ours: same tests, own chat prompt; harnesses differ",
                 rows, " %", 100, lambda n: n in HUMANEVAL_OURS,
                 note="Source: evalplus.github.io/results.json (copy in analysis/external/, sha256 e6837dc3…). Not a controlled comparison.")


def fig_bytes():
    return hbars("Weights read for every generated token (E16, 4.67 GB in total)",
                 "Token embeddings (350 MB) are not read in full: one row per token", BYTES_PER_TOKEN, " MB",
                 highlight=lambda n: n.startswith("output"), fmt="{:.0f}", label_w=200)


def fig_layers():
    import json
    d = json.loads((ROOT / "results/e2_layer_drop/summary.json").read_text())["layers"]
    L = sorted(int(k) for k in d)
    W, H, Lm, T, B = 900, 360, 60, 70, 50
    vmax = 0.8
    def py(v): return H - B - min(v, vmax) / vmax * (H - T - B)
    body = [text(24, 30, "Phase 2: cost of removing one whole layer (KL divergence vs original)", 16, INK, weight=600),
            text(24, 50, "Mean of Python code and Italian UI corpora; minimum at layer 21 (0.105, orange); layer 0 collapses the model (11.9, off scale)", 12, INK2)]
    for g in (0, 0.2, 0.4, 0.6, 0.8):
        body.append(f"<line x1='{Lm}' x2='{W - 20}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}'/>")
        body.append(text(Lm - 8, py(g) + 4, f"{g:.1f}", 11, MUTED, "end"))
    bw = (W - Lm - 30) / len(L) - 2
    for i, l in enumerate(L):
        v = (d[str(l)]["code_python"]["kld"] + d[str(l)]["ui_it"]["kld"]) / 2
        x = Lm + 5 + i * (bw + 2)
        color = S[1] if l == 21 else (NEUTRAL if v > vmax else S[0])
        body.append(vbar(x, H - B, bw, H - B - py(v), color))
        if l in (0, 21) or l % 5 == 0:
            body.append(text(x + bw / 2, H - B + 16, str(l), 10, MUTED, "middle"))
    body.append(text((Lm + W) / 2, H - 10, "layer removed", 12, INK2, "middle"))
    return svg(W, H, body, "Layer sensitivity", "KL divergence after removing each layer")


def fig_jako():
    langs = JAKO["languages"]
    W, H, Lm, T, B = 700, 340, 60, 92, 50
    vmax = 50
    def py(v): return H - B - v / vmax * (H - T - B)
    body = [text(24, 30, "Selective language removal: perplexity on unseen man pages", 16, INK, weight=600),
            text(24, 50, "1248 FFN neurons (0.28 %) specific to Japanese/Korean switched off; Chinese is kept", 12, INK2)]
    body += legend(24, 74, [("original", NEUTRAL), ("ja/ko neurons off", S[0])])
    for g in range(0, 51, 10):
        body.append(f"<line x1='{Lm}' x2='{W - 20}' y1='{py(g):.1f}' y2='{py(g):.1f}' stroke='{GRID}'/>")
        body.append(text(Lm - 8, py(g) + 4, str(g), 11, MUTED, "end"))
    gw = (W - Lm - 20) / len(langs)
    for i, lg in enumerate(langs):
        x0 = Lm + i * gw + gw * 0.2
        for j, (key, color) in enumerate((("original", NEUTRAL), ("ja/ko neurons off", S[0]))):
            v = JAKO[key][i]
            x = x0 + j * (gw * 0.3 + 2)
            body.append(vbar(x, H - B, gw * 0.3, H - B - py(v), color))
            body.append(text(x + gw * 0.15, py(v) - 6, f"{v:g}", 11, INK, "middle"))
        body.append(text(x0 + gw * 0.3, H - B + 18, lg, 12, INK2, "middle"))
    return svg(W, H, body, "Language ablation", "Perplexity of Japanese, Korean and Chinese before and after removing ja/ko neurons")


def fig_think():
    W, rowh, top, label_w = 900, 28, 70, 190
    tmax = 3600
    body = [text(24, 30, "Thinking mode: length of reasoning and accuracy (coding-v1, 2 seeds, 8192 tokens)", 16, INK, weight=600),
            text(24, 50, "Bars: mean tokens per answer (shorter = faster task completion); label: tasks passed of 32", 12, INK2)]
    for i, (name, ok, tok) in enumerate(THINK):
        y = top + i * rowh
        hl = name.startswith("E16 λ 0.15")
        body.append(text(24 + label_w - 8, y + 14, name, 12, INK if hl else INK2, "end", 600 if hl else 400))
        bw = (W - label_w - 230) * tok / tmax
        body.append(hbar(24 + label_w, y + 3, bw, 16, S[0] if hl else (NEUTRAL if name == "Original" else "#9dbfe8")))
        body.append(text(30 + label_w + bw, y + 15, f"{tok} tokens · {ok}/32 passed", 12, INK, weight=600 if hl else 400))
    return svg(W, top + len(THINK) * rowh + 16, body, "Thinking length", "Tokens per answer and accuracy in thinking mode")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("fig1_phase2_quality", fig_quality), ("fig2_pruning_tradeoff", fig_pruning),
                     ("fig3_batch_cost", fig_batch), ("fig4_fa_patch", fig_fa), ("fig5_speculative", fig_spec),
                     ("fig6_agent", fig_agent), ("fig7_e17_perplexity", fig_e17),
                     ("fig8_humaneval_external", fig_humaneval), ("fig9_bytes_per_token", fig_bytes),
                     ("fig10_layer_sensitivity", fig_layers), ("fig11_language_ablation", fig_jako), ("fig12_thinking", fig_think)):
        (OUT / f"{name}.svg").write_text(fn())
        print("wrote", OUT / f"{name}.svg")


if __name__ == "__main__":
    main()
