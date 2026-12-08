"""Independent validator for the sealed extension run.

Reads only results/extension/runs.jsonl, results/extension/analysis.json, results/freeze.json and the
definitions in PROTOCOL.md. Imports nothing from src/ or scripts/. Recomputes the primary endpoint, the
mechanism check, the secondary measures and every count, checks trace identities, the cohort and the seal
hashes, then plants corruptions in memory and confirms each one is rejected.

Usage: python3 -B validate/validate_extension.py [--out results/extension-validation.json]
"""
import copy
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RUNS = "results/extension/runs.jsonl"
ANALYSIS = "results/extension/analysis.json"
FREEZE = "results/freeze.json"

# Fixed by PROTOCOL.md (Evaluation cohort, Methods, Analysis plan).
N, T, KS, SEEDS, PROTOCOLS = 100, 10, (11, 44), tuple(range(2001, 2021)), ("direct", "hybrid")
HONEST, CAP, MARGIN, Z = N - T, 20000, 0.05, 1.96
TOL = 1e-12
# Secondary measures as stated in the stage 9 record, rounded to 1 decimal: (protocol, k) -> (mean, sd).
STATED_SECONDARY = {("direct", 11): (149.3, 12.7), ("hybrid", 11): (73.5, 5.3),
                    ("direct", 44): (33.0, 1.9), ("hybrid", 44): (22.1, 0.9)}


def sha256(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def mean(xs):
    return sum(xs) / len(xs)


def var(xs):
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def recompute(rows):
    """Endpoint definitions from PROTOCOL.md, written from the text, not from the producer's code."""
    pairs = {}
    for r in rows:
        pairs.setdefault((r["k"], r["seed"]), {})[r["protocol"]] = r
    ratio = {k: [] for k in KS}
    early = {k: [] for k in KS}
    unfinished = {}
    for (k, _s), p in sorted(pairs.items()):
        d, h = p.get("direct"), p.get("hybrid")
        if d is None or h is None or d["rounds"] is None or h["rounds"] is None:
            unfinished[k] = unfinished.get(k, 0) + 1
            continue
        ratio.setdefault(k, []).append(h["rounds"] / d["rounds"])
        tr = d["accepted_by_round"]
        # rounds spent before at least 45 of 90 uncorrupted hosts accept, over Direct's total rounds
        first = min(i for i, a in enumerate(tr) if a >= HONEST / 2)
        early.setdefault(k, []).append(first / d["rounds"])
    lo, hi = KS
    diff = mean(ratio[hi]) - mean(ratio[lo])
    se = math.sqrt(var(ratio[hi]) / len(ratio[hi]) + var(ratio[lo]) / len(ratio[lo]))
    ci = [diff - Z * se, diff + Z * se]
    if any(v > 2 for v in unfinished.values()):
        verdict = "inconclusive"
    elif ci[0] > MARGIN:
        verdict = "supported"
    elif -MARGIN < ci[0] and ci[1] < MARGIN:
        verdict = "tie"
    elif ci[1] < -MARGIN:
        verdict = "opposite"
    else:
        verdict = "inconclusive"
    sec = {}
    for proto in PROTOCOLS:
        for k in KS:
            xs = [r["rounds"] for r in rows if r["protocol"] == proto and r["k"] == k and r["rounds"] is not None]
            sec[f"{proto}_k{k}"] = {"mean": mean(xs), "sd": math.sqrt(var(xs)), "n": len(xs)}
    return {"mean_ratio": {str(k): mean(ratio[k]) for k in KS},
            "sd_ratio": {str(k): math.sqrt(var(ratio[k])) for k in KS},
            "n_pairs": {str(k): len(ratio[k]) for k in KS},
            "diff_hi_minus_lo": diff, "ci95": ci, "verdict": verdict,
            "mechanism_early_fraction_direct": {str(k): mean(early[k]) for k in KS},
            "unfinished_pairs": {str(k): v for k, v in unfinished.items()},
            "secondary_rounds": sec,
            "hybrid_below_direct": sum(1 for p in pairs.values()
                                       if "direct" in p and "hybrid" in p
                                       and p["hybrid"]["rounds"] < p["direct"]["rounds"]),
            "pairs_total": len(pairs)}


def content_checks(rows, analysis):
    """Every check that depends on the data itself (not on file hashes), so planted corruptions must fail here."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = [(k, s, p) for k in KS for s in SEEDS for p in PROTOCOLS]
    got = [(r.get("k"), r.get("seed"), r.get("protocol")) for r in rows]
    add("row count is 80 (2 k x 20 seeds x 2 protocols)", len(rows) == 80, f"{len(rows)} rows")
    add("cohort membership matches PROTOCOL.md", sorted(got) == sorted(expected),
        f"{len(set(got) ^ set(expected))} keys differ")
    add("row order matches the runner's fixed loop order (k, seed, protocol)", got == expected)
    add("n = 100 and t = 10 on every row", all(r.get("n") == N and r.get("t") == T for r in rows))
    bad_trace = []
    for r in rows:
        tr, rd = r["accepted_by_round"], r["rounds"]
        ok = (rd is not None and 0 < rd <= CAP and len(tr) == rd + 1 and tr[0] == r["k"]
              and all(a <= b for a, b in zip(tr, tr[1:])) and tr[-1] == HONEST and tr[-2] < HONEST
              and all(0 <= a <= HONEST for a in tr))
        if not ok:
            bad_trace.append((r["k"], r["seed"], r["protocol"]))
    add("trace identities: len = rounds + 1, starts at k, nondecreasing, first reaches 90 at the last round",
        not bad_trace, f"{len(bad_trace)} of {len(rows)} rows fail" + (f", first {bad_trace[0]}" if bad_trace else ""))
    try:
        rc = recompute(rows)
    except (ValueError, KeyError, ZeroDivisionError, TypeError) as e:
        add("recompute", False, repr(e))
        return checks, None
    for k in map(str, KS):
        add(f"mean ratio k = {k}", abs(rc["mean_ratio"][k] - analysis["mean_ratio"][k]) < TOL,
            f"{rc['mean_ratio'][k]:.6f} vs {analysis['mean_ratio'][k]:.6f}")
        add(f"sd ratio k = {k}", abs(rc["sd_ratio"][k] - analysis["sd_ratio"][k]) < TOL)
        add(f"pairs k = {k} is 20", rc["n_pairs"][k] == analysis["n_pairs"][k] == 20, f"{rc['n_pairs'][k]}")
        add(f"mechanism early share k = {k}", abs(rc["mechanism_early_fraction_direct"][k]
                                                 - analysis["mechanism_early_fraction_direct"][k]) < TOL,
            f"{rc['mechanism_early_fraction_direct'][k]:.6f}")
    add("primary endpoint (difference k = 44 minus k = 11)", abs(rc["diff_hi_minus_lo"] - analysis["diff_hi_minus_lo"]) < TOL,
        f"{rc['diff_hi_minus_lo']:.6f} vs {analysis['diff_hi_minus_lo']:.6f}")
    add("95% interval", all(abs(a - b) < TOL for a, b in zip(rc["ci95"], analysis["ci95"])),
        f"[{rc['ci95'][0]:.6f}, {rc['ci95'][1]:.6f}]")
    add("verdict matches the protocol rule", analysis["verdict"].split(":")[0] == rc["verdict"], rc["verdict"])
    add("unfinished pairs", rc["unfinished_pairs"] == analysis["unfinished_pairs"] == {}, str(rc["unfinished_pairs"]))
    add("mechanism direction (share lower at k = 44)",
        rc["mechanism_early_fraction_direct"]["44"] < rc["mechanism_early_fraction_direct"]["11"])
    for (proto, k), (m, sd) in STATED_SECONDARY.items():
        s = rc["secondary_rounds"][f"{proto}_k{k}"]
        add(f"stated secondary {proto} k = {k}: mean {m}, sd {sd}",
            round(s["mean"], 1) == m and round(s["sd"], 1) == sd and s["n"] == 20,
            f"{s['mean']:.2f}, {s['sd']:.2f}, n {s['n']}")
    return checks, rc


def main():
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "results/extension-validation.json"
    with open(os.path.join(PKG, RUNS)) as f:
        rows = [json.loads(line) for line in f]
    with open(os.path.join(PKG, ANALYSIS)) as f:
        analysis = json.load(f)
    with open(os.path.join(PKG, FREEZE)) as f:
        seal = json.load(f)

    checks = []
    broken = [rel for rel, h in seal["files"].items()
              if not os.path.exists(os.path.join(PKG, rel)) or sha256(rel) != h]
    checks.append({"name": "seal hashes in results/freeze.json match the files", "ok": not broken,
                   "detail": f"{len(seal['files']) - len(broken)} of {len(seal['files'])} match"})
    cc, rc = content_checks(rows, analysis)
    checks += cc

    def rejected(mutate):
        r2, a2 = copy.deepcopy(rows), copy.deepcopy(analysis)
        mutate(r2, a2)
        res, _ = content_checks(r2, a2)
        return not all(c["ok"] for c in res)

    def reorder_rows(r, a):
        r[0], r[2] = r[2], r[0]

    def reorder_scores(r, a):
        r[0]["rounds"], r[40]["rounds"] = r[40]["rounds"], r[0]["rounds"]

    def score_change(r, a):
        r[1]["rounds"] += 1
        r[1]["accepted_by_round"].insert(-1, r[1]["accepted_by_round"][-2])

    def summary_change(a_rows, a):
        a["diff_hi_minus_lo"] += 0.001

    def drop_pair(r, a):
        del r[78:80]

    def swap_seed(r, a):
        r[79]["seed"] = r[78]["seed"] = 2021

    def label_flip(r, a):
        r[0]["protocol"], r[1]["protocol"] = "hybrid", "direct"

    tests = [("swap two rows (reorder)", reorder_rows),
             ("swap rounds between two runs (reorder scores)", reorder_scores),
             ("one run's rounds plus 1 with a consistent trace (score change)", score_change),
             ("primary endpoint in analysis.json plus 0.001 (score change)", summary_change),
             ("drop the last seed pair (membership change)", drop_pair),
             ("relabel the last seed as 2021 (membership change)", swap_seed),
             ("swap direct and hybrid labels on one seed (label flip)", label_flip)]
    corruption = [{"name": n, "rejected": rejected(m)} for n, m in tests]

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption)
    rec = {"validator": "validate/validate_extension.py",
           "inputs": {RUNS: sha256(RUNS), ANALYSIS: sha256(ANALYSIS), FREEZE: sha256(FREEZE)},
           "passed": passed, "checks": checks, "corruption_tests": corruption,
           "recomputed": {"primary_endpoint": rc["diff_hi_minus_lo"] if rc else None,
                          "ci95": rc["ci95"] if rc else None, "verdict": rc["verdict"] if rc else None,
                          "mean_ratio": rc["mean_ratio"] if rc else None,
                          "mechanism_early_fraction_direct": rc["mechanism_early_fraction_direct"] if rc else None,
                          "secondary_rounds": rc["secondary_rounds"] if rc else None,
                          "hybrid_below_direct_pairs": f"{rc['hybrid_below_direct']} of {rc['pairs_total']}" if rc else None}}
    path = os.path.join(PKG, out)
    with open(path, "x") as f:  # never overwrite a validation record
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in corruption)} of {len(corruption)}",
                      "primary_endpoint": rec["recomputed"]["primary_endpoint"]}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
