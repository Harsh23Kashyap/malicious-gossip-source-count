"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    runs = {(r["protocol"], r["k"], r["seed"]): r for r in (json.loads(l) for l in open(os.path.join(PKG, "results", "extension", "runs.jsonl")) if l.strip())}
    seen = 0
    for case in data["cases"]:
        for proto in ("direct", "hybrid"):
            src = runs.get((proto, case["k"], case["seed"]))
            if not src:
                problems.append(f"case k={case['k']} seed={case['seed']} {proto} not in runs.jsonl")
                continue
            seen += 1
            for field in ("rounds", "accepted_by_round"):
                if src[field] != case[proto][field]:
                    problems.append(f"case k={case['k']} seed={case['seed']} {proto} {field} differs")
            if src["n"] != case["n"] or src["t"] != case["t"]:
                problems.append(f"case k={case['k']} seed={case['seed']} n or t differs")
    if seen != len(runs):
        problems.append(f"{seen} of {len(runs)} runs projected")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    import hashlib
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
