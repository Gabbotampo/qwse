"""Pick alpha for E12 from the DEV screen (HumanEval dev[16:], thinking): most passes, then fewest mean tokens.
Must also not pass fewer problems than the unsteered base; otherwise print 'none'."""
import glob
import json


def stats(tag):
    s = json.load(open(sorted(glob.glob(f"results/{tag}/quality_*/summary.json"))[-1]))
    t = s["tasks"]
    return sum(x.get("passed", False) for x in t), sum(x["gen_tokens"] for x in t) / len(t)


base = stats("e12_screen_base")
cand = {a: stats(f"e12_screen_l28_a{a}") for a in ("1.0", "0.5")}
best = max(cand, key=lambda a: (cand[a][0], -cand[a][1]))
print(best if cand[best][0] >= base[0] else "none")
