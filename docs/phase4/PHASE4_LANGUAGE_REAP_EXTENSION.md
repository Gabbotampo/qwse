# Phase 4 extension — language-aware REAP (proposal, 2026-11-15)

Status: **proposal requested by the owner on 2026-11-15; not part of the frozen Phase 4 plan, and nothing in it is
authorised to run.** It does not change any frozen document, DEV or held-out suite, or hash. Every experiment
below needs a separate explicit authorisation. The new tests it defines must be written and frozen before they
are used on any variant.

Evidence labels: **[V]** verified by a measurement in this project; **[I]** inference or hypothesis; **[E]** estimate.

## 1. What Phases 1–2 already did (dense Qwen3-8B)

Tools and results to reuse, not reinvent:

| step | method | result | status |
|---|---|---|---|
| tokenizer analysis | `analysis/languages/tokenizer_analysis.py` | script classes of the vocabulary; non-Latin tails | [V] |
| E4, activations per language | `llama-imatrix` per corpus; neuron energy = mean a² · ‖down[:, i]‖²; `activation_by_corpus.py` | language-specific neurons only in layers 0–4 and 21–35, almost none in 5–20; en~zh similarity 0.77–0.81 in layers 9–16, above en~it | [V] |
| E5, ja/ko neuron ablation | 1248 neurons (0.28 % of the FFN) zeroed byte-exactly, random control of the same size | ui_ja PPL 6.05 → 22.6, ui_ko 6.95 → 40.8; code, en, it, zh at noise level; about 100× selectivity against the random control | [V] in-sample |
| E5 out of sample (inside E6c) | nll-heldout-v1 man pages | ja 5.27 → 18.3, ko 5.92 → 49.1, i.e. the removal generalised | [V] |
| E6c, combined with 5 % FFN pruning | — | sampled coding 47/80 vs 43/80 (p = 0.63); zh held-out +4.8 % (from the 5 % pruning, not from the ja/ko removal); Japanese questions answered in Chinese, Korean ones in another language | [V] |
| embeddings | `embedding_analysis.py` | scripts are separable at the input; output rows of hangul, Arabic, Hebrew and Thai have low norms | [V] |
| `qwse_p4.langprune` | selectivity share per corpus; candidates must be unremarkable on protected corpora; two independent statistics must agree | prototype, analysis only, synthetic tests | [V] code, no real run |

What was **not** shown in Phases 1–2:
- Anything about Mixture-of-Experts routing. The 8B is dense: its unit was the FFN neuron, not the expert.
- Arabic, Hebrew, Hindi or Thai: never profiled, no corpora built.
- Any speed or memory gain from language removal. It was 0.28 % of the FFN, so it was negligible by
  construction [V].
- Reasoning, thinking or agentic effects. The removal was checked on KLD/PPL and sampled coding only.

## 2. What changes for Qwen3.6-35B-A3B

- **The unit is the routed expert**: 40 layers × 256, each 512 wide, 8 active per token plus one shared expert.
- **Language specialisation may be concentrated in some experts or spread over many [I].** In the dense model it
  lived at the edges of the network. Whether whole experts become language-specific in an MoE has to be measured.
  If specificity is only partial (an expert serves Japanese and also code), removal costs more than in E5, because
  an expert cannot be cut finer than its 512 neurons without changing the architecture.
- **Removing an expert is a lossless slice of the GGUF** (`gguf_prune`, verified at levels M and F-structural). The
  router then selects the top 8 among the remaining experts, so routing is rebalanced rather than zeroed.
  - Equivalence to check at level M before use [I]: masking an expert's router logit with −∞ should give the same
    output as slicing it out (softmax over the remaining experts, top-8, renormalised).
- **Tokenizer and vocabulary stay unchanged** (decision 3). This proposal touches routed experts only, never the
  embeddings or the output head.

## 3. Languages to profile, and why

| group | languages | role | why |
|---|---|---|---|
| protected | it, en, zh | must not regress | owner's decision; zh also stays because of its structural role found in E4 |
| primary candidates | ja, ko, ar, he, hi, th | possible removal | own scripts (kana, hangul, Arabic, Hebrew, Devanagari, Thai), so their routing is least likely to share token-level experts with it/en/zh [I]; ja/ko were already separable in the dense model [V] |
| special case | ja | candidate, high risk | shares Han characters with zh; E4/E5 found ja and zh separable at the neuron level [V], but this must be re-verified on experts |
| secondary candidates | ru, el (Cyrillic, Greek) | profile; candidates only if clearly separable | separate scripts, but frequent in technical text and maths symbols |
| shared-script controls | de, fr, es, pt | profile only, never candidates in this phase | they share the Latin token space with it/en; profiling them measures how much "language" routing is really script routing |
| found by analysis | any further language with a clear expert signature | profile | the owner allowed languages identified by the analysis |

Corpora:
- **Calibration** (`calib-lang-v1`, new, frozen before use): about 60k characters per language.
  - Sources: installed gettext catalogues and documentation (the builder of `calib-v1`, extended).
  - Excluded: every source used by nll-v1, nll-heldout-v1, the language probes and zh-dev-v1.
  - The same 13-word and 12-character contamination checks apply.
- **DEV measurement** (`lang-dev-v1`, new, frozen before use): disjoint texts of the same languages, plus answer-
  language probes.
  - For he, hi and th no probes exist yet. They would be authored by the AI assistant and labelled as such, as
    for zh-dev-v1.

## 4. Profiling method (extends E4 from neurons to experts)

All statistics come from routing captures (`llama-qwse-moe`: top-8 ids, gate weights and per-expert output norms
per token) on the calibration corpora. Each corpus is captured on its own.

For layer L, expert e and corpus c:
1. **Frequency** f_c(e): share of tokens of c whose top-8 contains e.
2. **Gate mass** g_c(e): mean gate weight of e over the tokens of c.
3. **REAP saliency** s_c(e): mean over the tokens routed to e of gate weight × ‖expert output‖, times f_c(e).
   This is REAP's criterion computed per corpus, already implemented as `reap.corpus_scores`.
4. **Language share** σ_c(e) = s̃_c(e) / Σ_c' s̃_c'(e), on corpus-normalised saliencies (`langprune.selectivity`).
5. **Overlap between languages**: Jaccard of the top-k saliency sets per layer, and the centred cosine of the
   log-saliency profiles (the E4 similarity, at expert level). Overlap is reported per layer: the edges and the
   middle of the network are expected to differ [I, from E4].
6. **Contribution to coding, reasoning and agentic work**: the same statistics on code_*, reasoning, tools and
   repo_multifile.
7. **Stability**: every statistic is computed on two disjoint halves of each corpus. A candidate must be selected
   by both halves, and by both REAP saliency and frequency (`langprune.agree`).

Usage is not importance. Two further measurements estimate importance, without building a variant if the runtime
mask of §2 is verified:
8. **Causal effect of a candidate set**: mask the set at run time, then measure KLD and NLL against the unmasked
   base on protected and non-priority texts. This is E5's design.
9. **Random control of the same size**: the same number of experts per layer, drawn at random from outside the
   candidate set. A selective set must hurt the target language far more than the control does, and the
   protected corpora no more than the control does (E5 found 100× selectivity [V]).

## 5. Selection rule (fixed before any variant is measured)

An expert (L, e) is a removal candidate only if all of these hold:
- **(a) Mostly non-priority:** σ_NP(e) ≥ 0.6, where σ_NP is the summed share of the candidate languages.
- **(b) Low on each protected language:** for it, en and zh separately, s̃_p(e) ≤ 0.5 × median over the layer.
- **(c) Low on coding, reasoning and agentic corpora:** the same condition as (b), on each corpus separately.
- **(d) Stable:** selected by both corpus halves and by both statistics.
- **(e) Not a load-bearing generalist:** not in the top 10 % of the layer by total saliency over all corpora. An
  expert used heavily by Arabic can still carry shared concepts. It is not removed just for that.

Per-layer budgets are not uniform: the number removed in layer L is whatever passes (a)–(e), capped at 25 % of the
layer. Layers 0 and 39 (the edges) are reported apart, since E4 put the language-specific capacity there [V, dense].

Ratios: language-aware REAP is compared with plain REAP **at the same total removed fraction**, so that only the
selection rule differs. The totals come from the frozen REAP DEV curve (20/30/40/50 %). Language-aware selection
replaces the lowest-saliency experts that plain REAP would remove with the eligible language candidates; the
protected-corpus scores decide everything else.

## 6. Validation (tests defined and frozen before use)

| what | test | pass |
|---|---|---|
| loss in non-priority languages (the intended effect) | lang-dev-v1 NLL/KLD per language; answer-language probes | reported, no threshold; the effect must exceed the random control's |
| Italian, English | existing language probes (≥ 9/10); KLD on nll-v1 it/en; HumanEval DEV in Italian prompts | thresholds of PHASE4_EVAL_CRITERIA |
| Chinese | zh-dev-v1 (a)–(d); KLD on zh texts | ≥ base − 1 per set |
| coding | HumanEval DEV; ctx32k-dev-v1 | ≥ base − 1; ≥ 2 of 3 |
| reasoning and thinking | thinking screen | as frozen |
| agentic | agent-dev-24-v1 | ≥ base − 1 (a pruned model must not lose agentic ability) |
| refusals | refusal-dev-v1 | as frozen |

Memory and speed are measured separately, never inferred from the expert count:
- checkpoint size;
- process RSS and the memory taken by the expert cache;
- decode and prefill tok/s at 4k and 32k (PERF_PROTOCOL);
- Janas cache hit rate.

[I] **Experts used mainly by unused languages are rarely loaded during Italian, English or code work, so removing
them may barely change the cache hit rate or decode speed.** The main gain may be file size. Only the
measurement decides.

## 7. Where it belongs in Phase 4: decision

The options were:
- **A.** Add it as a criterion inside the planned REAP stage.
- **B.** Run it as a separate experimental arm.
- **C.** Postpone it.

**Recommendation: B, run in the REAP stage, on the base model, against plain REAP at the same removed fraction.**
- **Not A.** Folding it into the REAP stage would make it impossible to tell whether a quality or speed change
  comes from the language rule or from REAP itself.
- **Not inside the transplant experiment.** The transplant's main question (do AgentWorld experts raise agentic
  ability?) is answered on the unpruned model. Mixing language pruning into that variant would confound it.
- **Not C.** The profiling costs little if it shares the routing captures of T0-d. The extra language corpora add
  an estimated 30–40 % to the capture time [E], and they can be captured in the same runs. Postponing would
  repeat that work later.
- **Concretely**, after authorisation:
  1. Profile during T0-d, analysis only, with no removal.
  2. Write and freeze `calib-lang-v1` and `lang-dev-v1` first.
  3. In the REAP stage, add exactly **one** language-aware variant at the REAP ratio chosen by the curve, next to
     plain REAP at the same ratio.
  4. If its selection overlaps plain REAP's by Jaccard ≥ 0.9, the variant is not built: the rule changes nothing.
     Plain REAP calibrated on protected corpora already tends to remove experts that only unused languages need,
     because they score low there [I].

## 8. Risks

- **Shared representations [I].** An expert active mainly on Arabic may still encode concepts used by reasoning in
  other languages. Rule (e), the causal mask test and the random control address it, but cannot prove its absence.
- **Han coupling.** Removing ja-heavy experts may hurt zh. zh-dev-v1 and zh KLD are gating tests. In the dense
  model this did not happen (zh KLD 0.009 [V]), but experts are coarser units.
- **Behaviour drift.** As in E6c, prompts in removed languages may get answers in another language [V]. That is
  acceptable for unused languages, but a mixed-language prompt (code with Japanese comments) may degrade. To be
  measured on lang-dev-v1.
- **No speed gain** (§6), which is possible.
- **Small DEV sets.** Language tests detect large changes only; KLD on texts carries most of the signal.

## 9. Costs [E] (nothing authorised)

| step | time | RAM / GTT | disk |
|---|---|---|---|
| write and freeze calib-lang-v1, lang-dev-v1 | 2–3 h of authoring and checks, no model | — | < 50 MB |
| extra corpora in the T0-d captures | +30–40 % of the capture time (T0-d itself is still unmeasured) | as T0-d | +2–4 GB of captures |
| analysis (statistics, selection, overlaps) | < 1 h CPU | < 4 GB | — |
| runtime-mask check at level M (tiny model) | < 1 h | — | — |
| causal mask tests (KLD) on the base, if llama.cpp can run the 35B KLD on this machine | about 1 h per candidate set [E]; if not feasible, done on the variant instead | to be measured | — |
| one language-aware REAP variant (GGUF slice) | build minutes; full DEV about 9 h | as T0-a | 15–17 GB |
