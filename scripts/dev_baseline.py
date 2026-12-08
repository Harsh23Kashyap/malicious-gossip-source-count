"""Development-slice baseline (pre-seal). Writes results/dev/baseline.jsonl and refuses to overwrite it."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import gossip  # noqa: E402

OUT = os.path.join(HERE, "..", "results", "dev", "baseline.jsonl")
CELLS = [(100, t, s) for t in (0, 5, 10) for s in (1001, 1002, 1003)]
if "--big" in sys.argv:
    OUT = OUT.replace("baseline.jsonl", "baseline-n1000.jsonl")
    CELLS = [(1000, 10, 1001)]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "x") as f:
    for n, t, seed in CELLS:
        for proto in ("direct", "youngest", "hybrid"):
            t0 = time.time()
            r = gossip.run(proto, n=n, t=t, k=t + 1, seed=seed)
            rec = {"protocol": proto, "n": n, "t": t, "k": t + 1, "seed": seed, "rounds": r["rounds"],
                   "accepted_by_round": r["trace"], "seconds": round(time.time() - t0, 2)}
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(proto, n, t, seed, r["rounds"], rec["seconds"], flush=True)
