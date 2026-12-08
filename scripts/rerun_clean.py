"""Clean rerun of the sealed extension into results/rerun/, compared exactly against results/extension/.

Uses the existing locked venv (no new environment build). Run with bytecode and caches off:
PYTHONDONTWRITEBYTECODE=1 environment/.venv/bin/python -B scripts/rerun_clean.py
Re-runs both methods (Hybrid, and Direct as the control) for every seed and k, then the sealed analysis
function on the new rows. Compares per PROTOCOL.md "Rerun tolerance": identical rounds and traces for every
run, identical analysis. Wall-clock "seconds" is excluded. Writes results/rerun.json once.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
import analyze  # noqa: E402
import run_extension  # noqa: E402
from prt import integrity  # noqa: E402

OLD = os.path.join(PKG, "results", "extension")
NEW_REL = "results/rerun"


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def main():
    os.makedirs(os.path.join(PKG, NEW_REL), exist_ok=True)
    t0 = time.time()
    run_extension.main(out_rel=f"{NEW_REL}/runs.jsonl")
    new_rows = load(os.path.join(PKG, NEW_REL, "runs.jsonl"))
    new_an = json.loads(json.dumps(analyze.summarize(new_rows)))
    with integrity.open_new(os.path.join(PKG, NEW_REL, "analysis.json")) as f:
        json.dump(new_an, f, indent=1)
    old_rows = load(os.path.join(OLD, "runs.jsonl"))
    with open(os.path.join(OLD, "analysis.json")) as f:
        old_an = json.load(f)

    diffs = []
    if len(old_rows) != len(new_rows):
        diffs.append(f"row count {len(old_rows)} vs {len(new_rows)}")
    fields = ("protocol", "n", "t", "k", "seed", "rounds", "accepted_by_round")
    for i, (a, b) in enumerate(zip(old_rows, new_rows)):
        for fld in fields:
            if a.get(fld) != b.get(fld):
                diffs.append(f"row {i} {fld}")
    for key in old_an:
        if old_an[key] != new_an.get(key):
            diffs.append(f"analysis.{key}: {old_an[key]} vs {new_an.get(key)}")
    rec = {"label": "clean rerun",
           "environment": "existing locked venv (environment/uv.lock), no rebuild; PYTHONDONTWRITEBYTECODE=1, python -B, "
                          "scripts/__pycache__ and src/__pycache__ removed before the run",
           "commands": ["cd toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 "
                        "<pkg>/environment/.venv/bin/python -B <pkg>/scripts/rerun_clean.py"],
           "methods": ["hybrid", "direct (control)"],
           "runs_compared": f"{min(len(old_rows), len(new_rows))} of {len(old_rows)}",
           "compared": [f"results/extension/runs.jsonl[*].{f}" for f in fields]
                       + [f"results/extension/analysis.json#/{k}" for k in old_an],
           "excluded_fields": ["runs.jsonl[*].seconds (wall-clock timing)"],
           "tolerances": {"all compared fields": "exact (PROTOCOL.md Rerun tolerance)"},
           "outputs": [f"{NEW_REL}/runs.jsonl", f"{NEW_REL}/analysis.json"],
           "seconds": round(time.time() - t0, 1),
           "matched": not diffs, "differences": diffs}
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "runs_compared", "differences", "seconds")}, indent=1))
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
