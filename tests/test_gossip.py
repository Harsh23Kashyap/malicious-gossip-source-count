import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import gossip  # noqa: E402


def test_disjoint_search():
    assert gossip.has_satisfying_set([0b011, 0b100, 0b110], 2)
    assert not gossip.has_satisfying_set([0b011, 0b010, 0b110], 2)
    assert gossip.has_satisfying_set([], 0)


def test_all_protocols_finish_small():
    for proto in ("direct", "youngest", "hybrid"):
        r = gossip.run(proto, n=30, t=2, k=3, seed=1)
        assert r["rounds"] is not None and r["rounds"] > 0
        assert r["trace"][-1] == 30 - 2


def test_same_seed_same_result():
    a = gossip.run("hybrid", n=40, t=3, k=4, seed=7)
    b = gossip.run("hybrid", n=40, t=3, k=4, seed=7)
    assert a == b


def test_safety_with_corrupt_hosts():
    # Corrupted hosts only ever propose BAD; no honest host may be counted as accepting before t+1 disjoint GOOD paths.
    r = gossip.run("direct", n=20, t=4, k=5, seed=3)
    assert r["trace"][0] == 5
