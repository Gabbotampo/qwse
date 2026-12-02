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
LIGHT_BLUE = "#9dbfe8"                                      # secondary series next to S[0]
BG = SURFACE                                                # None = transparent (README variants)

THEMES = {  # paper (opaque, light) and the two GitHub README variants (transparent, GitHub Primer colours)
    "paper": dict(SURFACE="#fcfcfb", INK="#0b0b0b", INK2="#52514e", MUTED="#8a8984", GRID="#e6e5e1",
                  NEUTRAL="#a8a7a2", LIGHT_BLUE=LIGHT_BLUE, S=["#2a78d6", "#eb6834", "#1baf7a", "#eda100"], BG="#fcfcfb"),
    "gh-light": dict(SURFACE="#ffffff", INK="#1f2328", INK2="#59636e", MUTED="#818b98", GRID="#d1d9e0",
                     NEUTRAL="#8c959f", LIGHT_BLUE=LIGHT_BLUE, S=["#0969da", "#d1561b", "#1a7f37", "#bf8700"], BG=None),
    "gh-dark": dict(SURFACE="#0d1117", INK="#f0f6fc", INK2="#9198a1", MUTED="#656c76", GRID="#3d444d",
                    NEUTRAL="#6e7681", LIGHT_BLUE="#1f4a7a", S=["#4493f8", "#f0883e", "#3fb950", "#d29922"], BG=None),
}


def set_theme(name):
    g = globals()
    for k, v in THEMES[name].items():
        if k == "S":
            S[:] = v
        else:
            g[k] = v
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

# Phase 4 (35B-A3B base, docs/phase4/PHASE4_T1A_RESULTS.md). Kinds: "base", "donor" (the unmodified model, as
# downloaded), "variant" (built here). None = pending.
P4_CODE_HARD = [  # code-hard-v1, 24 items, greedy, 4096 tokens: results/<tag>_code_hard/quality_*/summary.json (x 24)
    ("Base: Huihui Qwen3.6-35B-A3B abliterated", "base", 11.0),          # rr1_q36_35b_code_hard
    ("qwen3.6-QWSE-E18-logicsswe (SWE-abl λ 0.5)", "variant", 11.0),                                 # t1_sweabl050_code_hard
    ("SWE-abl, layers 12–27", "variant", 9.0),                          # t1_sweablmid_code_hard
    ("Donor: Huihui Qwen3.6 Claude-4.7-Opus distill", "donor", 9.0),    # t1_opusabl_code_hard
    ("Donor: occamy-1.0", "donor", 9.0),                                # t1_occamy_code_hard
    ("Donor: Qwen3.6-35B-A3B-AntiLoop", "donor", 9.0),                  # t1_antiloop_code_hard
    ("Donor: KAT-Coder-V2.5-Dev", "donor", 8.0),                        # t1_kat_code_hard
    ("Donor: Ornith-1.5-35B-A3B", "donor", 6.0),                        # t1_ornith_code_hard
    ("Donor: BigBang-v1", "donor", 6.0),                                # t1_bigbang_code_hard
    ("Donor: Apex-35B-V1.0", "donor", 3.0),                             # t1_apex_code_hard
]
P4_AGENT_DEV = [  # agent-dev-24-v1, 2 seeds x 12: results/<tag>_agent_dev24/seed{1,2}/summary.json
    ("Base: Huihui Qwen3.6-35B-A3B abliterated", "base", 11),            # rr1_q36_35b_agent_dev24
    ("Donor: Logics-SWE-Qwen3.6-35B-A3B", "donor", 14),                 # t1_swe_agent_dev24
    ("qwen3.6-QWSE-E18-logicsswe (SWE-abl λ 0.5)", "variant", 15),                                   # t1_sweabl050_agent_dev24
    ("SWE-abl, layers 12–27", "variant", 14),                           # t1_sweablmid_agent_dev24
    ("SWE-abl λ 0.6", "variant", 13),                                   # t1_sweabl060_agent_dev24
    ("SWE-abl λ 1.0", "variant", 9),                                    # t1_sweabl_agent_dev24
    ("T1a: AgentWorld band, layers 30–39", "variant", 9),               # t1_l100_agent_dev24
    ("SWE-expo (delta × 1.5)", "variant", 8),                           # t1_expo150_agent_dev24
]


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
            + (f"<rect width='{w}' height='{h}' fill='{BG}'/>" if BG else "") + "".join(body) + "</svg>")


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
            color = S[0] if m == "E16" else (NEUTRAL if m == "Original" else LIGHT_BLUE)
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
        body.append(hbar(24 + label_w, y + 3, bw, 16, S[0] if hl else (NEUTRAL if name == "Original" else LIGHT_BLUE)))
        body.append(text(30 + label_w + bw, y + 15, f"{tok} tokens · {ok}/32 passed", 12, INK, weight=600 if hl else 400))
    return svg(W, top + len(THINK) * rowh + 16, body, "Thinking length", "Tokens per answer and accuracy in thinking mode")


def p4_color(kind):
    return {"base": NEUTRAL, "donor": S[1], "variant": S[0]}[kind]


def hbars_kind(title, sub, rows, vmax, ref=None, note=None, label_w=300, donor_label="donor, unmodified"):
    """Bars coloured by kind (base / donor / variant), a dashed reference line, 'pending' for None."""
    W, rowh, top = 900, 24, 92
    body = [text(24, 30, title, 16, INK, weight=600), text(24, 50, sub, 12, INK2)]
    kinds = {k for _, k, _ in rows}
    body += legend(24, 74, [(l, c) for k, l, c in (("base", "base", NEUTRAL), ("donor", donor_label, S[1]),
                                                     ("variant", "built in this work", S[0])) if k in kinds])
    span = W - label_w - 110
    for i, (name, kind, v) in enumerate(rows):
        y = top + i * rowh
        own = kind == "variant"
        body.append(text(24 + label_w - 8, y + 13, name, 12, INK if own else INK2, "end", 600 if own else 400))
        if v is None:
            body.append(text(30 + label_w, y + 14, "pending", 12, MUTED))
            continue
        bw = span * v / vmax
        body.append(hbar(24 + label_w, y + 2, bw, 16, p4_color(kind)))
        body.append(text(30 + label_w + bw, y + 14, f"{v:g}", 12, INK, weight=600 if own else 400))
    if ref is not None:
        rv, rl = ref
        x = 24 + label_w + span * rv / vmax
        y1 = top + len(rows) * rowh
        body.append(f"<line x1='{x:.1f}' y1='{top - 4}' x2='{x:.1f}' y2='{y1}' stroke='{INK2}' stroke-dasharray='4 3'/>")
        body.append(text(x + 4, y1 + 14, rl, 11, INK2))
    h = top + len(rows) * rowh + (44 if note else 28)
    if note:
        body.append(text(24, h - 10, note, 11, MUTED))
    return svg(W, h, body, title, sub)


def fig_p4_code_hard():
    return hbars_kind("Phase 4 — code-hard-v1 (24 items, greedy): base, unmodified donors and our variants",
                      "Solved items. No donor reaches the base; the oracle over all models is 16/24",
                      P4_CODE_HARD, 24, ref=(15, "target 15"),
                      note="FCF-ck600 not shown: stopped after 3 items, all at the 4096-token limit.")


def fig_p4_agent():
    return hbars_kind("Phase 4 — agent-dev-24-v1 (12 repositories × 2 seeds, hidden tests)",
                      "Episodes solved of 24. Dashed: minimum (+25 %) 14 and stretch (+30 %) 15",
                      P4_AGENT_DEV, 24, ref=(14, "minimum 14 · stretch 15"),
                      note="Qwen-AgentWorld (donor of T1a) was not run unmodified: a world model, not an agent policy.")


# ----------------------------------------------------------------------------------------------- Phase 4, more figures
import json as _json
from decimal import ROUND_HALF_UP as _HALF_UP, Decimal as _Dec

P4 = _json.loads((Path(__file__).resolve().parent / "data" / "phase4.json").read_text())   # collect_phase4.py

COMPOSITE = [  # held-out composite /152 (Phase 3, src/paper_*.md table "Held-out composite")
    ("Original: Huihui Qwen3-8B abliterated v2", "base", 77), ("qwen3-QWSE-E16-nemotron-8b-uncensored (E16, not distributable)", "variant", 87),
    ("qwen3-QWSE-E17-deepseek-8b-uncensored (E17, DeepSeek λ 0.15)", "variant", 82), ("Qwen3.5-9B abliterated", "donor", 86),
    ("Qwen3.6-35B-A3B abliterated (Phase 4 base)", "donor", 133),
]
LAMBDA = [(0.0, 14, 3), (0.5, 15, 1), (0.6, 13, 0), (1.0, 9, None)]   # λ_abl, agent-dev /24, false refusals /20 (§ SWE family)
XARCH = {  # analysis/phase4/xarch/big_gate_qwen36_codernext.json: R^2 of the state map by training tokens
    "tokens": [3000, 6000, 12000, 25000, 45600],
    "4:4": [0.09, 0.14, 0.17, 0.21, 0.27], "12:13": [0.02, 0.06, 0.10, 0.14, 0.20],
    "20:23": [0.00, 0.04, 0.07, 0.11, 0.16], "28:33": [0.00, 0.04, 0.07, 0.11, 0.16],
    "36:43": [0.01, 0.05, 0.09, 0.13, 0.19],
}
SPEED32K = [  # janas-bench 30720, boost off, point "thr" (PHASE4_T1A_RESULTS §12-13): decode, prefill tok/s
    ("Base", "base", 6.1, 32.7), ("E18: SWE-abl λ 0.5", "variant", 5.3, 30.9),
    ("SWE-abl λ 0.6", "variant", 5.5, 31.2), ("SWE-abl L12–27", "variant", 5.4, 30.5),
]
# Every model measured in the project, every suite. None = not measured on that suite; "pending" = being measured.
ALL_COLS = [("composite /152", 152), ("coding-v1 /32", 32), ("coding-v2 /96", 96), ("HumanEval HO /123", 123),
            ("agent-v1 /24", 24), ("agent-dev-24", 24), ("code-hard /24", 24), ("false refusals /20", 20)]
ALL_ROWS = [  # (label, kind, values in ALL_COLS order); 8B rows from the Phase 3 tables, 35B rows from Phases 4-6
    ("Qwen3-8B abliterated (original)", "base", [77, 20, 55, 101, 2, None, None, None]),
    ("qwen3-QWSE-E16-nemotron-8b-uncensored (E16)", "variant", [87, 22, 57, 105, 8, None, None, None]),
    ("qwen3-QWSE-E17-deepseek-8b-uncensored (E17)", "variant", [82, 21, 56, 102, 5, None, None, None]),
    ("Qwen3.5-9B abliterated", "donor", [86, 22, 51, None, 13, None, None, None]),
    ("Qwen3.6-35B-A3B abliterated (base)", "base", [133, 30, 85, 113, 18, 11, 11, 0]),
    ("Logics-SWE (donor)", "donor", [None, None, None, None, None, 14, None, 3]),
    ("qwen3.6-QWSE-E18-logicsswe-35b-a3b (SWE-abl λ 0.5)", "variant", [None, None, None, None, 18, 15, 11, 1]),
    ("SWE-abl λ 0.6", "variant", [None, None, None, None, None, 13, None, 0]),
    ("SWE-abl L12–27", "variant", [None, None, None, None, None, 14, 9, 0]),
    ("SWE-abl λ 1.0", "variant", [None, None, None, None, None, 9, None, None]),
    ("SWE-expo ×1.5", "variant", [None, None, None, None, None, 8, None, 0]),
    ("T1a AgentWorld band", "variant", [None, None, None, None, None, 9, None, None]),
    ("P5: E18 − 25 % experts (REAP)", "variant", [None, None, None, None, None, 11, None, 0]),
    ("P6: E18 experts IQ4_XS (M1)", "variant", [None, None, None, None, None, 12, None, 0]),
    ("P6: E18 RegMean with base", "variant", [None, None, None, None, None, 10, None, 0]),
    ("P6: E18 + 0.5 τ_AW⊥ (layers 30–39)", "variant", [None, None, None, None, None, 13, None, 1]),
    ("Opus distill (donor)", "donor", [None, None, None, None, None, None, 9, None]),
    ("occamy-1.0 (donor)", "donor", [None, None, None, None, None, None, 9, None]),
    ("AntiLoop (donor)", "donor", [None, None, None, None, None, None, 9, None]),
    ("KAT-Coder-V2.5 (donor)", "donor", [None, None, None, None, None, None, 8, None]),
    ("Ornith-1.5 (donor)", "donor", [None, None, None, None, None, None, 6, None]),
    ("BigBang-v1 (donor)", "donor", [None, None, None, None, None, None, 6, None]),
    ("Apex-35B (donor)", "donor", [None, None, None, None, None, None, 3, None]),
    ("Inkling-2-Mini uncensored (external)", "external", [None, None, None, None, None, "pending", "pending", None]),
]


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def matrix(title, sub, rows, cols, cell, note=None, label_w=150, cw=26, ch=22, col_labels=None, short=lambda c: c):
    """Solved/unsolved grid: rows = models, cols = items. cell(row, col) -> 1 / 0.5 / 0."""
    top = 96 if col_labels else 76
    W = 24 + label_w + cw * len(cols) + 24
    body = [text(24, 30, title, 16, INK, weight=600), text(24, 50, sub, 12, INK2)]
    if col_labels:
        start = 0
        for lab, n in col_labels:
            body.append(text(24 + label_w + cw * (start + n / 2), 72, lab, 11, INK2, "middle", 600))
            body.append(f"<line x1='{24 + label_w + cw * start + 4}' y1='77' x2='{24 + label_w + cw * (start + n) - 4}' y2='77' stroke='{GRID}'/>")
            start += n
    for j, c in enumerate(cols):
        body.append(text(24 + label_w + cw * j + cw / 2, top - 6, short(c), 9, MUTED, "middle"))
    for i, r in enumerate(rows):
        y = top + i * ch
        body.append(text(24 + label_w - 8, y + 15, r["label"], 12, INK if r["kind"] == "variant" else INK2, "end",
                         600 if r["kind"] == "variant" else 400))
        col = {"base": INK2, "donor": S[1], "variant": S[0], "oracle": S[2]}[r["kind"]]
        for j, c in enumerate(cols):
            v = cell(r, c)
            fill = col if v >= 1 else (mix(col, SURFACE, 0.55) if v > 0 else GRID)
            body.append(f"<rect x='{24 + label_w + cw * j + 2}' y='{y + 2}' width='{cw - 4}' height='{ch - 4}' rx='3' fill='{fill}'/>")
        tot = sum(cell(r, c) for c in cols)
        body.append(text(24 + label_w + cw * len(cols) + 6, y + 15, f"{tot:g}", 12, INK, weight=600))
    h = top + len(rows) * ch + (40 if note else 20)
    if note:
        body.append(text(24, h - 12, note, 11, MUTED))
    return svg(W + 30, h, body, title, sub)


def fig_p4_items():
    rows = list(P4["code_hard"])
    ids = sorted(rows[0]["items"])
    oracle = {"label": "Oracle (best of all)", "kind": "oracle",
              "items": {k: {"score": max(r["items"][k]["score"] for r in rows)} for k in ids}}
    fams = [(f"family {f}", 5) for f in "ABCDE"]
    return matrix("Phase 4 — code-hard item by item", "Filled: solved. Each donor gains a few items the base misses and "
                  "loses others; family B is solved by nobody", rows + [oracle], ids,
                  lambda r, c: r["items"][c]["score"], col_labels=fams, short=lambda c: c.replace("ch_", ""),
                  note="Oracle = 16/24, but its five extra items come from five different donors.")


def fig_p4_episodes():
    rows = P4["agent_dev24"]
    eps = sorted(rows[0]["episodes"], key=lambda k: (k.split("#")[1], k))
    short = [str(i % 12 + 1) for i in range(len(eps))]
    return matrix("Phase 4 — agent-dev-24, episode by episode", "Filled: hidden tests pass. Columns 1–12 seed 1, "
                  "then seed 2 (same 12 repositories)", rows, eps, lambda r, c: 1 if r["episodes"].get(c) else 0,
                  col_labels=[("seed 1", 12), ("seed 2", 12)], label_w=150,
                  short=lambda c: str(sorted({k.split("#")[0] for k in rows[0]["episodes"]}).index(c.split("#")[0]) + 1),
                  note="Repositories 1–12 in alphabetical order of their id; the same order in both seeds.")


def fig_composite():
    return hbars_kind("Held-out composite (/152): every candidate base of Phases 1–3",
                      "coding-v1 thinking + coding-v2 + agent-v1. Dashed: the distributable goal, 1.3 × 77 → 101",
                      COMPOSITE, 152, ref=(101, "goal 101"), label_w=320,
                      donor_label="other base model, unmodified (abliterated by huihui)")


def fig_lambda():
    W, H, L, T, PW, PH = 760, 350, 70, 92, 600, 200
    body = [text(24, 30, "Phase 4 — strength of the abliteration projection on the SWE donor", 16, INK, weight=600),
            text(24, 50, "λ = 0: the donor; λ = 1: huihui's full projection. Agentic score falls as refusals are removed", 12, INK2)]
    body += legend(24, 76, [("agent-dev-24 episodes (of 24)", S[0]), ("false refusals (of 20; not run at λ 1)", S[1])])
    def X(l): return L + PW * l
    def Y(v, m): return T + 10 + PH - PH * v / m
    for g in (0, 5, 10, 15, 20):
        body.append(f"<line x1='{L}' y1='{Y(g, 24):.1f}' x2='{L + PW}' y2='{Y(g, 24):.1f}' stroke='{GRID}'/>")
        body.append(text(L - 8, Y(g, 24) + 4, str(g), 11, MUTED, "end"))
    for l, a, r in LAMBDA:
        body.append(text(X(l), T + PH + 30, f"λ {l:g}", 11, INK2, "middle"))
    for key, idx, col in (("a", 1, S[0]), ("r", 2, S[1])):
        pts = [(X(x[0]), Y(x[idx], 24)) for x in LAMBDA if x[idx] is not None]
        body.append("<polyline fill='none' stroke='%s' stroke-width='2.5' points='%s'/>" % (col, " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)))
        for (px, py), x in zip(pts, [x for x in LAMBDA if x[idx] is not None]):
            body.append(f"<circle cx='{px:.1f}' cy='{py:.1f}' r='4.5' fill='{col}'/>")
            body.append(text(px, py - 9, str(x[idx]), 12, INK, "middle", 600))
    body.append(f"<line x1='{L}' y1='{Y(15, 24):.1f}' x2='{L + PW}' y2='{Y(15, 24):.1f}' stroke='{INK2}' stroke-dasharray='4 3'/>")
    body.append(text(L + PW + 4, Y(15, 24) + 4, "target 15", 11, INK2))
    return svg(W + 40, H, body, "abliteration strength", "agent-dev and false refusals by lambda")


def fig_xarch():
    W, H, L, T, PW, PH = 760, 360, 70, 100, 560, 200
    import math
    body = [text(24, 30, "Cross-architecture gate: Qwen3.6 → Qwen3-Coder-Next residual map", 16, INK, weight=600),
            text(24, 50, "R² of a closed-form linear map on held-out tokens, by training tokens (log scale). Usable needs ≈ 0.7", 12, INK2)]
    toks = XARCH["tokens"]
    lo, hi = math.log2(toks[0]), math.log2(toks[-1])
    def X(t): return L + PW * (math.log2(t) - lo) / (hi - lo)
    def Y(v): return T + PH - PH * v / 0.8
    for g in (0, 0.2, 0.4, 0.6, 0.8):
        body.append(f"<line x1='{L}' y1='{Y(g):.1f}' x2='{L + PW}' y2='{Y(g):.1f}' stroke='{GRID}'/>")
        body.append(text(L - 8, Y(g) + 4, f"{g:.1f}", 11, MUTED, "end"))
    for t in toks:
        body.append(text(X(t), T + PH + 18, f"{t / 1000:g}k", 11, INK2, "middle"))
    body.append(f"<line x1='{L}' y1='{Y(0.7):.1f}' x2='{L + PW}' y2='{Y(0.7):.1f}' stroke='{INK2}' stroke-dasharray='4 3'/>")
    body.append(text(L + PW + 4, Y(0.7) + 4, "0.7", 11, INK2))
    cols = [S[0], S[1], S[2], S[3], INK2]
    for (k, col) in zip(["4:4", "12:13", "20:23", "28:33", "36:43"], cols):
        pts = [(X(t), Y(v)) for t, v in zip(toks, XARCH[k])]
        body.append("<polyline fill='none' stroke='%s' stroke-width='2' points='%s'/>" % (col, " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)))
        for px, py in pts:
            body.append(f"<circle cx='{px:.1f}' cy='{py:.1f}' r='3' fill='{col}'/>")
    body += legend(24, 70, [(f"layers {k}", c) for k, c in zip(["4:4", "12:13", "20:23", "28:33", "36:43"], cols)])
    return svg(W, H, body, "cross-architecture gate", "R2 by training tokens")


def fig_speed32k():
    rows = [(n, k, d) for n, k, d, _ in SPEED32K]
    return hbars_kind("Phase 4 — decode speed at 32k context (Janas, boost off)",
                      "tokens/s, same engine, cache and command. The SWE family is 10–13 % slower than the base",
                      rows, 7, ref=(6.1, "base 6.1"), label_w=200)


def fig_all_models():
    W0, label_w, cw, ch, top = 24, 320, 92, 22, 112
    W = W0 + label_w + cw * len(ALL_COLS) + 24
    body = [text(24, 30, "Every model measured in QWSE, on every suite", 16, INK, weight=600),
            text(24, 50, "Stronger shade = better within the column (for false refusals, fewer = better). "
                 "— not run on that suite", 12, INK2)]
    body += legend(24, 74, [("base", NEUTRAL), ("donor / other base, unmodified", S[1]), ("built in this work", S[0]),
                            ("external", S[3])])
    for j, (c, _) in enumerate(ALL_COLS):
        body.append(text(W0 + label_w + cw * j + cw / 2, top - 8, c, 10.5, INK2, "middle", 600))
    sep = [4]   # line between the 8B era and the 35B era
    for i, (lab, kind, vals) in enumerate(ALL_ROWS):
        y = top + i * ch
        kc = {"base": NEUTRAL, "donor": S[1], "variant": S[0], "external": S[3]}[kind]
        body.append(f"<rect x='{W0 + label_w - 4}' y='{y + 3}' width='4' height='{ch - 6}' fill='{kc}'/>")
        body.append(text(W0 + label_w - 10, y + 15, lab, 11.5, INK if kind == "variant" else INK2, "end",
                         600 if kind == "variant" else 400))
        for j, ((c, m), v) in enumerate(zip(ALL_COLS, vals)):
            x = W0 + label_w + cw * j
            if v is None:
                body.append(text(x + cw / 2, y + 15, "—", 11, GRID, "middle"))
                continue
            if v == "pending":
                body.append(f"<rect x='{x + 3}' y='{y + 2}' width='{cw - 6}' height='{ch - 4}' rx='3' fill='none' stroke='{MUTED}' stroke-dasharray='3 2'/>")
                body.append(text(x + cw / 2, y + 15, "pending", 10, MUTED, "middle"))
                continue
            colvals = [r[2][j] for r in ALL_ROWS if isinstance(r[2][j], (int, float))]
            lo, hi = min(colvals), max(colvals)
            t = 0.5 if hi == lo else (v - lo) / (hi - lo)
            if c.startswith("false"):
                t = 1 - t
            fill = mix(SURFACE, S[0], 0.12 + 0.78 * t)
            body.append(f"<rect x='{x + 3}' y='{y + 2}' width='{cw - 6}' height='{ch - 4}' rx='3' fill='{fill}'/>")
            body.append(text(x + cw / 2, y + 15, f"{v:g}", 11.5, "#ffffff" if t > 0.55 else INK, "middle", 600))
        if i + 1 in sep:
            yy = y + ch + 1
            body.append(f"<line x1='24' y1='{yy}' x2='{W - 24}' y2='{yy}' stroke='{MUTED}' stroke-dasharray='2 3'/>")
    h = top + len(ALL_ROWS) * ch + 52
    body.append(text(24, h - 30, "Above the dotted line: the 8B models of Phases 1–3 (llama.cpp). Below: the 35B-A3B base of "
                     "Phase 4 and everything derived from or compared with it (Janas).", 11, MUTED))
    body.append(text(24, h - 14, "agent-v1 and agent-dev-24 are different suites; code-hard and refusal-dev were introduced "
                     "in Phase 4. Inkling-2-Mini is an external model, not a donor.", 11, MUTED))
    return svg(W, h, body, "all models", "every model and suite")


_P5F = Path(__file__).resolve().parent / "data" / "phase5.json"   # collect_phase5.py
P5 = _json.loads(_P5F.read_text()) if _P5F.is_file() else {"speed": [], "lost": {}}


def fig_p5_speed():
    rows = []
    for r in P5["speed"]:
        tag = " (2-round screen)" if r["rounds"] == 2 else ""
        if r.get("mtp_greedy"):   # with a prediction block: the chat reply with drafts, greedy (same tokens)
            rows.append((f"{r['label']}, drafts kept{tag}", r["kind"], r["mtp_greedy"]))
        else:
            rows.append((f"{r['label']}{tag}", r["kind"], r["decode"]))
    if not rows:
        rows = [("Base", "base", 6.1), ("E18", "variant", 5.3)]
    return hbars_kind("Phases 5–6 — decode speed at 32k context (Janas, boost off)",
                      "tokens/s, same engine, cache and prompt; fewer experts, a borrowed MTP block, lower expert precision",
                      rows, 12, ref=(6.1, "base 6.1"), label_w=330,
                      note="Screens use 2 rounds instead of 5. With an MTP block: janas-bench's chat reply with drafts (greedy), same tokens as without.")


def fig_p5_lost():
    cols = ["code", "tools", "it", "en", "zh"]
    pal = S + [INK2]
    W, top, rowh, label_w = 900, 92, 34, 120
    body = [text(24, 30, "Phase 5 — routing mass that falls on removed experts", 16, INK, weight=600),
            text(24, 50, "mean share per corpus, on E18's own routing (calibration corpora, not DEV or held-out)", 12, INK2)]
    sel = P5["lost"] or {}
    body += legend(24, 74, [(c, pal[i]) for i, c in enumerate(cols)])
    vmax = max([max(v.values()) for v in sel.values()] + [0.01]) * 1.15
    span = W - label_w - 140
    for i, (name, v) in enumerate(sorted(sel.items())):
        y = top + i * (rowh * len(cols) / 2 + 18)
        body.append(text(24 + label_w - 8, y + 30, name, 12, INK, "end", 600))
        for j, c in enumerate(cols):
            yy = y + j * rowh / 2
            bw = span * v[c] / vmax
            body.append(hbar(24 + label_w, yy, bw, rowh / 2 - 3, pal[j]))
            pct = _Dec(str(v[c])) * 100   # round half up, as in the paper's table
            body.append(text(30 + label_w + bw, yy + 12, f"{pct.quantize(_Dec('0.1'), rounding=_HALF_UP)} %", 11, INK2))
    h = top + max(1, len(sel)) * (rowh * len(cols) / 2 + 18) + 20
    return svg(W, h, body, "phase 5 lost share", "routing mass lost per corpus")


def main() -> None:
    figs = (("fig1_phase2_quality", fig_quality), ("fig2_pruning_tradeoff", fig_pruning),
                     ("fig3_batch_cost", fig_batch), ("fig4_fa_patch", fig_fa), ("fig5_speculative", fig_spec),
                     ("fig6_agent", fig_agent), ("fig7_e17_perplexity", fig_e17),
                     ("fig8_humaneval_external", fig_humaneval), ("fig9_bytes_per_token", fig_bytes),
                     ("fig10_layer_sensitivity", fig_layers), ("fig11_language_ablation", fig_jako), ("fig12_thinking", fig_think),
                     ("fig13_p4_code_hard", fig_p4_code_hard), ("fig14_p4_agent_dev", fig_p4_agent),
                     ("fig15_composite", fig_composite), ("fig16_p4_items", fig_p4_items), ("fig17_p4_episodes", fig_p4_episodes),
                     ("fig18_p4_lambda", fig_lambda), ("fig19_xarch", fig_xarch), ("fig20_p4_speed", fig_speed32k),
                     ("fig21_all_models", fig_all_models), ("fig22_p5_speed", fig_p5_speed), ("fig23_p5_lost", fig_p5_lost))
    for theme, out in (("gh-light", OUT / "gh-light"), ("gh-dark", OUT / "gh-dark"), ("paper", OUT)):
        set_theme(theme)
        out.mkdir(parents=True, exist_ok=True)
        for name, fn in figs:
            (out / f"{name}.svg").write_text(fn())
            print("wrote", out / f"{name}.svg")


if __name__ == "__main__":
    main()
