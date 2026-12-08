# Baseline fidelity

Written before the baseline ran. No code, logs or outputs were released with the paper, so this baseline is a reimplementation from the pseudocode (Sects. 3.2 to 3.6), run on a development slice only.

## Reported

Minsky and Schneider 2003, Sect. 5.2 and Fig. 5 (journal page 59). Mean of 10 runs per point, worst-case adversary (corrupted hosts act as age-0 sources of a wrong update). Text: at n = 100 "Direct Diffusion and Youngest Diffusion perform similarly, while the number of rounds for completion of Hybrid Diffusion is approximately one third"; at n = 1000 Direct "increases by nearly a factor of 10" while Youngest and Hybrid "increase by only a few rounds". Our visual readings of Fig. 5 at t = 10, approximate: n = 100 Direct about 150, Youngest about 145, Hybrid about 50 rounds; n = 1000 Direct about 900, Hybrid about 50 rounds.

## Ours

- Own Python implementation, standard library only (src/gossip.py), evidence label: actual local execution.
- Choices for details the paper does not state: k = t + 1 uncorrupted sources (the smallest k the model allows); S = 2t + 1 stored samples, as stated for Fig. 6; one gossip partner per host per round, uniform over the other n - 1 hosts; every host reads its partner's state from the start of the round; no path length cap; satisfying sets found by exact backtracking over pairwise disjoint paths.
- Development slice: n = 100, t in {0, 5, 10}, 3 seeds (1001 to 1003) per cell, plus n = 1000, t = 10, 1 seed (1001) per protocol if it fits the time box. These seeds are not reused in the sealed evaluation.

## Tolerance

Fixed before running:
- Ordering at n = 100, t = 10: Hybrid mean below both Direct and Youngest means. Required.
- Ratio Hybrid / Direct at n = 100, t = 10 between 0.2 and 0.5 (paper about 0.33).
- Direct at n = 100, t = 10 within a factor of 2 of the visual reading: 75 to 300 rounds. Wide because k is unstated and the reading is off a printed plot.
- If run, n = 1000, t = 10: Direct at least 4 times its n = 100 value, Hybrid at most 2 times its n = 100 value.
- Anything outside these bounds is recorded as a discrepancy with a decision, not tuned away.

## Verdict

Run 2026-12-06 on the development slice, evidence label actual local execution. Logs: results/dev/baseline.jsonl, baseline.log, baseline-n1000.jsonl, baseline-n1000.log, youngest-S-diagnostic.log.

Means over 3 seeds at n = 100 (rounds): t = 0: Direct 10.0, Youngest 10.0, Hybrid 10.0. t = 5: Direct 90.7, Youngest 656.7, Hybrid 33.0. t = 10: Direct 156.0 (144, 158, 166), Youngest did not converge in 1 of 3 runs within 20,000 rounds (the other 2: 15,529 and 14,215), Hybrid 72.0 (71, 72, 73).

- Ordering at n = 100, t = 10, Hybrid below Direct and Youngest: within tolerance.
- Hybrid / Direct at n = 100, t = 10: 72.0 / 156.0 = 0.46, inside 0.2 to 0.5 but above the paper's "approximately one third".
- Direct at n = 100, t = 10: 156.0, inside 75 to 300 (visual reading about 150).
- n = 1000, t = 10, 1 seed: Direct 817 rounds, 5.2 times its n = 100 mean (tolerance at least 4); Hybrid 97 rounds, 1.35 times (tolerance at most 2). Both within tolerance. Youngest 14,421 rounds.

Discrepancy: Youngest Diffusion. The paper reports Youngest close to Direct (about 145 rounds at n = 100, t = 10); ours with S = 2t + 1 = 21 takes over 14,000 rounds or never finishes. Diagnostic (results/dev/youngest-S-diagnostic.log, n = 100, t = 10, 2 seeds): S = 42 gives 313 and 343 rounds, S = 84 gives 164 and 175 rounds. A likely cause, not measured: under the worst case t of the 2t + 1 age-0 sources carry the wrong update, so a share of the 21 slots holds wrong proposals and the rest rarely contain 11 disjoint correct paths. Decision: the Fig. 5 runs most likely used a larger S than 2t + 1, which the paper states only for Fig. 6. We do not tune S to match. Youngest is outside the claim we reproduce and is not used in the sealed extension; Direct and Hybrid, which the extension uses, are within tolerance.
