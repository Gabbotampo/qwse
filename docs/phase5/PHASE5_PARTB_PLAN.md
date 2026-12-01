# Phase 5 part B — language-aware expert removal (plan, frozen 2026-11-30, before any capture)

Owner's decisions (2026-11-30): language-targeted removal is part B of Phase 5; the deadline for Phases 5 and 6 is
6 December, so screens are short and full rows run only on what passes them. No training of any kind.
Method source: `docs/phase4/PHASE4_LANGUAGE_REAP_EXTENSION.md` §3–6, with the simplifications listed here.

## 1. Corpora (built and hashed before use: `FROZEN_phase5-partb.sha256`)

- `calib-lang-v1`: about 60 000 characters per language, from installed gettext catalogues and man pages
  (`analysis/phase5/build_calib_lang.py`); sources alternate between halves A and B. No source of nll-v1,
  nll-heldout-v1 or calib-v1; 13-word contamination check against every benchmark text (0 chunks dropped).
- `lang-dev-v1`: 12 000–15 000 characters per language from other files of the same pools (disjoint by file).
- Languages: **candidates** ja, ko, ar, he, hi, th; **controls** de, fr, es, pt (profiled, never removed).
  Protected: it, en, zh, code, tools (part A's capture on E18).

## 2. Selection (`analysis/phase5/lang_reap.py`)

Per layer, on REAP saliency × frequency per corpus, each corpus normalised to unit sum:
- (a) non-priority share σ_NP = summed share of the six candidate languages ≥ 0.6;
- (b) on it, en, zh separately: normalised saliency ≤ 0.5 × the layer's median over the experts still kept;
- (c) the same on code and tools;
- (d) selected on half A and on half B;
- (e) not in the top 10 % of the kept experts by saliency summed over the protected corpora. (The proposal summed
  over all corpora; that would protect exactly the strongest language specialists, so the sum is over what is
  kept. Fixed here, before any capture.)
- cap: 32 experts per layer (12.5 % of 256), highest σ_NP first.

Candidates are taken among the experts the part A finalist still has (E18 if no variant passed). Statistics are
from E18's routing, a proxy for the finalist's (the finalist is E18 minus experts).
**Random control:** per layer, the same number of experts drawn at random (seed 0) from the remaining kept experts.

## 3. Screen (before any full row)

PPL with `llama-perplexity` (3 chunks of 1024 tokens, CPU), paired on the same tokens, for the finalist, the
language variant and the control, on lang-dev-v1 (10 languages) and nll-v1 docs_it, docs_en, ui_zh, code_python.
**Pass:** the language variant within +2 % of the finalist on it, en, zh, code and on all four controls, and its PPL
increase above the control's on at least 4 of the 6 candidate languages. Otherwise part B ends with a negative
result and no full rows.

## 4. Acceptance rows (language variant only; in order; a failed row stops it)

R1 speed (2-round screen command) decode ≥ 6.1, prefill ≥ 30.9 · R2 false refusals ≤ 1/20 · R3 agent-dev-24 ≥ 14/24
· R4 code-hard ≥ 10/24 · R5 zh-dev ≥ 4/5 (E18 5/5 − 1) · R6 language fidelity 1.0. If all pass: held-out agent-v1
once, ≥ 18/24. The variant replaces the part A finalist only if it passes everything.

## 5. Reported regardless of outcome

Candidates per layer and language, the screen table, file size and expert-cache hit rate of the variant.
