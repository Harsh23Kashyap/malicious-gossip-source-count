"""Round-based simulator of Direct, Youngest and Hybrid Diffusion (Minsky and Schneider 2003, Sects. 3.2 to 3.6).

Our own implementation from the paper's pseudocode. Hosts 0..k-1 are uncorrupted sources of update GOOD,
hosts k..k+t-1 are corrupted and follow the Sect. 5.2 worst case: they act as sources of update BAD with age 0.
A proposal is (update, path) and a path is stored as a bitmask of host ids, so disjointness is a bitwise AND.
"""
import random

GOOD, BAD = 1, 2
INF = float("inf")


def has_satisfying_set(masks, need):
    """True if `need` pairwise disjoint bitmasks exist in `masks` (backtracking set packing)."""
    if need <= 0:
        return True
    masks = sorted(set(masks), key=lambda m: bin(m).count("1"))
    if len(masks) < need:
        return False

    def search(start, used, left):
        if left == 0:
            return True
        for i in range(start, len(masks) - left + 1):
            m = masks[i]
            if not m & used and search(i + 1, used | m, left - 1):
                return True
        return False

    return search(0, 0, need)


def run(protocol, n, t, k, seed, S=None, max_rounds=20000):
    """Return rounds until every uncorrupted host has accepted GOOD, plus a trace of accepted counts per round."""
    if protocol not in ("direct", "youngest", "hybrid"):
        raise ValueError(protocol)
    if not t < k <= n - t:
        raise ValueError("need t < k and k + t <= n")
    S = 2 * t + 1 if S is None else S
    rng = random.Random(seed)
    need = t + 1
    corrupt = set(range(k, k + t))
    honest = [h for h in range(n) if h not in corrupt]
    use_direct = protocol in ("direct", "hybrid")
    use_young = protocol in ("youngest", "hybrid")

    accepted = [h < k for h in range(n)]
    d_good = [h < k or h in corrupt for h in range(n)]
    d_update = [GOOD if h < k else BAD if h in corrupt else None for h in range(n)]
    D = [set() for _ in range(n)]
    pi = [None] * n
    age = [INF] * n
    for h in range(n):
        if h < k:
            pi[h], age[h] = (GOOD, 0), 0
        elif h in corrupt:
            pi[h], age[h] = (BAD, 0), 0
    Y = [[] for _ in range(n)]

    trace = [sum(accepted[h] for h in honest)]
    remaining = sum(1 for h in honest if not accepted[h])
    rnd = 0
    while remaining and rnd < max_rounds:
        rnd += 1
        snap_pi, snap_age, snap_d = list(pi), list(age), list(d_update)
        for h in honest:
            if h < k:
                continue
            j = rng.randrange(n - 1)
            j += j >= h
            changed = False
            if use_young:
                pj, aj = snap_pi[j], snap_age[j]
                if not age[h] < aj:
                    pi[h] = None if pj is None else (pj[0], pj[1] | (1 << j))
                age[h] = min(age[h], aj) + 1
                if pj is not None:
                    Y[h].append((pj[0], pj[1] | (1 << j)))
                    if len(Y[h]) > S:
                        Y[h].pop(0)
                    changed = True
            if use_direct and snap_d[j] is not None:
                if snap_d[j] == GOOD and j not in D[h]:
                    D[h].add(j)
                    changed = True
            if accepted[h] or not changed:
                continue
            masks = [1 << j2 for j2 in D[h]] if use_direct else []
            if use_young:
                masks += [p for u, p in Y[h] if u == GOOD]
            if has_satisfying_set(masks, need):
                accepted[h] = True
                remaining -= 1
                if use_direct:
                    d_update[h] = GOOD
        trace.append(sum(accepted[h] for h in honest))
    return {"rounds": rnd if not remaining else None, "trace": trace}
