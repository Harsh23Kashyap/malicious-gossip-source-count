"""Sealed extension runner: Direct and Hybrid Diffusion at n = 100, t = 10, k in {11, 44}, seeds 2001 to 2020.

Refuses to start if the seal in results/freeze.json is missing or broken, and refuses to overwrite its output.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import gossip  # noqa: E402
from prt import integrity  # noqa: E402

N, T = 100, 10
KS = (11, 44)
SEEDS = tuple(range(2001, 2021))
PROTOCOLS = ("direct", "hybrid")


def main(pkg=PKG, out_rel="results/extension/runs.jsonl", seeds=SEEDS):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal: results/freeze.json missing")
    broken = integrity.check_seal(pkg)
    if broken:
        raise SystemExit(f"seal broken: {broken}")
    out = os.path.join(pkg, out_rel)
    with integrity.open_new(out) as f:
        for k in KS:
            for seed in seeds:
                for proto in PROTOCOLS:
                    t0 = time.time()
                    r = gossip.run(proto, n=N, t=T, k=k, seed=seed)
                    rec = {"protocol": proto, "n": N, "t": T, "k": k, "seed": seed, "rounds": r["rounds"],
                           "accepted_by_round": r["trace"], "seconds": round(time.time() - t0, 3)}
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
    return out


if __name__ == "__main__":
    print(main())
