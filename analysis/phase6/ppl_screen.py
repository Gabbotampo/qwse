"""Phase 6 PPL screen: the part B PPL routine (analysis/phase5/lang_reap.py, frozen) on the protected corpora only
(nll-v1 docs_it, docs_en, ui_zh, code_python; 3 x 1024 tokens each), paired on the same tokens across models.

  python analysis/phase6/ppl_screen.py GGUF TAG       # writes results/phase5_ppl/<TAG>.json
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase5"))
import lang_reap  # noqa: E402

lang_reap.CAND, lang_reap.CONTROL = [], []          # no lang-dev texts: only it, en, zh, code
lang_reap.ppl(Path(sys.argv[1]), sys.argv[2])
