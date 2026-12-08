# Exposure ledger

What was run and seen before the seal, so the sealed evaluation can be judged against it.

- 2026-12-06, dev baseline: Direct, Youngest, Hybrid at n = 100, t in {0, 5, 10}, k = t + 1, seeds 1001 to 1003; n = 1000, t = 10, seed 1001. Outputs seen in full (results/dev/).
- 2026-12-06, Youngest S diagnostic: n = 100, t = 10, k = 11, S in {21, 42, 84}, seeds 1001 and 1002. Seen in full.
- 2026-12-06, discriminating-power check: Direct and Hybrid at n = 100, t = 10, k in {11, 44}, seeds 1001 to 1005. Seen in full: mean Hybrid / Direct ratio 0.488 at k = 11 and 0.657 at k = 44 (results/dev/power-check.log). The direction of the primary endpoint was therefore seen on development seeds before the seal.
- Evaluation seeds 2001 to 2020 were not run before the seal.
