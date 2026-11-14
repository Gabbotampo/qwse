"""Pick the steering layer for E12: highest held-out AUC among the middle layers 12..28 (SEAL steers a
middle-late layer; early layers carry lexical features, the last ones the output distribution)."""
import json
import sys
from pathlib import Path

rep = json.loads(Path(sys.argv[1]).read_text())
cand = {int(l): v["auc_heldout"] for l, v in rep["layers"].items() if 12 <= int(l) <= 28}
print(max(cand, key=cand.get))
