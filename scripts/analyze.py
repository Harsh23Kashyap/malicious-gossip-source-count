"""Primary endpoint and mechanism check for the sealed extension. Reads runs.jsonl, writes analysis.json once."""
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

MARGIN = 0.05


def early_fraction(trace, honest):
    """Share of rounds before at least half the uncorrupted hosts accepted."""
    rounds = len(trace) - 1
    early = next(i for i, a in enumerate(trace) if a >= honest / 2)
    return early / rounds if rounds else 0.0


def summarize(rows, n=100, t=10):
    by = {}
    for r in rows:
        by.setdefault((r["k"], r["seed"]), {})[r["protocol"]] = r
    ratio, early, unfinished = {}, {}, {}
    for (k, _seed), pair in sorted(by.items()):
        d, h = pair["direct"], pair["hybrid"]
        if d["rounds"] is None or h["rounds"] is None:
            unfinished[k] = unfinished.get(k, 0) + 1
            continue
        ratio.setdefault(k, []).append(h["rounds"] / d["rounds"])
        early.setdefault(k, []).append(early_fraction(d["accepted_by_round"], n - t))
    ks = sorted(ratio)
    lo, hi = ks[0], ks[-1]
    diff = st.mean(ratio[hi]) - st.mean(ratio[lo])
    se = (st.variance(ratio[hi]) / len(ratio[hi]) + st.variance(ratio[lo]) / len(ratio[lo])) ** 0.5
    ci = (diff - 1.96 * se, diff + 1.96 * se)
    if any(v > 2 for v in unfinished.values()):
        verdict = "inconclusive: more than 2 unfinished pairs at one k"
    elif ci[0] > MARGIN:
        verdict = "supported: ratio rises with k by more than the margin"
    elif ci[1] < MARGIN and ci[0] > -MARGIN:
        verdict = "tie: difference inside the equivalence margin"
    elif ci[1] < -MARGIN:
        verdict = "opposite: ratio falls with k"
    else:
        verdict = "inconclusive"
    return {
        "mean_ratio": {str(k): st.mean(v) for k, v in ratio.items()},
        "sd_ratio": {str(k): st.stdev(v) for k, v in ratio.items()},
        "n_pairs": {str(k): len(v) for k, v in ratio.items()},
        "diff_hi_minus_lo": diff, "ci95": ci, "verdict": verdict,
        "mechanism_early_fraction_direct": {str(k): st.mean(v) for k, v in early.items()},
        "unfinished_pairs": {str(k): v for k, v in unfinished.items()},
    }


if __name__ == "__main__":
    src = os.path.join(PKG, "results", "extension", "runs.jsonl")
    with open(src) as f:
        rows = [json.loads(line) for line in f]
    res = summarize(rows)
    with integrity.open_new(os.path.join(PKG, "results", "extension", "analysis.json")) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
