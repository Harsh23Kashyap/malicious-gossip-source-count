# Protocol: source count and Hybrid Diffusion's advantage

## Status at registration

UNRUN; locally frozen. Registered 2026-12-06 before any evaluation seed was run. The development slice (seeds 1001 to 1005) was run and seen; see results/exposure-ledger.md, which records that the direction of the primary endpoint was seen on development seeds.

## Question

Does Hybrid Diffusion's advantage over Direct Diffusion, which Minsky and Schneider (2003, Sect. 5.2, Fig. 5) report as about one third of Direct's rounds at n = 100, depend on the number of uncorrupted source hosts k, which the paper does not state?

## Hypothesis

At n = 100, t = 10, under the Sect. 5.2 worst-case adversary, the mean Hybrid / Direct round ratio is higher at k = 44 than at k = 11 by more than 0.05. Mechanism: Direct is slow while fewer than half the hosts have accepted (Sect. 3.1); more sources shorten that phase, leaving Hybrid less to gain.

## Data

Synthetic. Hosts 0 to k - 1 are uncorrupted sources, hosts k to k + 9 are corrupted and act as age-0 sources of a wrong update; the rest start empty. No external data.

## Evaluation cohort

Rule fixed now: n = 100, t = 10, k in {11, 44}, seeds 2001 to 2020 (20 seeds per k), each seed running both Direct and Hybrid. 40 Direct runs and 40 Hybrid runs. Development slice used before the seal: seeds 1001 to 1005, not reused.

## Methods

Our own simulator (src/gossip.py), reimplemented from pseudocode 3.2 to 3.6: one partner per host per round, uniform over the other n - 1 hosts; partner state read from the start of the round; S = 2t + 1 = 21 samples for Hybrid's Youngest part; satisfying sets found by exact backtracking over pairwise disjoint paths; cap of 20,000 rounds. Runner: scripts/run_extension.py (checks the seal, refuses to overwrite). Analysis: scripts/analyze.py.

## Control

Direct Diffusion on the same seed, n, t and k. It is the paper's own baseline and the strongest equally informed comparison for Hybrid, which runs Direct inside it.

## Primary endpoint

Difference in mean Hybrid / Direct round ratio, k = 44 minus k = 11, with a 95% normal interval. Numerical target: lower interval bound above 0.05. Development estimate (5 seeds per k, seen before the seal): 0.657 minus 0.488 = 0.17.

## Analysis plan

- Independent unit: one seed at one k, giving one Hybrid / Direct ratio (the two protocols on a seed are paired; seeds are independent).
- Clustering: none beyond the pairing; the two k arms use the same seed numbers but separate host layouts, so they are treated as independent samples.
- Minimum detectable effect and sample size: development pooled standard deviation of the ratio 0.063 (5 seeds per k). With 20 seeds per k the standard error of the difference is 0.063 x sqrt(2/20) = 0.020, the 95% half width is 0.039 (precision floor: at most 0.05), and the minimum detectable effect at 80% power and two-sided alpha 0.05 is 2.80 x 0.020 = 0.056. 10 seeds per k gives a half width of 0.055, above the floor, so 20 is the smallest cohort that clears it.
- Discriminating power on the development slice: the paper's ordering (Hybrid below Direct) held in 10 of 10 development pairs; the development difference 0.17 is 4.4 times the planned half width.
- Discordant-pair floor: not applicable (continuous endpoint, not a paired win or loss count).
- Equivalence margin for a tie: plus or minus 0.05 on the difference.
- Method: Welch-style standard error, verdict rules in scripts/analyze.py: supported if the lower bound is above 0.05; tie if the interval lies inside plus or minus 0.05; opposite if the upper bound is below minus 0.05; inconclusive otherwise.
- Seeds: 2001 to 2020, fixed.
- Inconclusive: any interval that crosses 0.05 or minus 0.05 without meeting a rule above, or more than 2 of 20 pairs per k unfinished at the round cap.
- Mechanism check: mean share of Direct's rounds spent before at least 45 of 90 uncorrupted hosts accept, at k = 11 versus k = 44. The mechanism is supported only if this share is lower at k = 44.

## Secondary measures

Mean and standard deviation of rounds for each protocol and k; number of runs unfinished at the round cap.

## Costs

Estimated under 30 s of CPU for 80 runs (development runs at n = 100, t = 10 took under 0.2 s each). No GPU, no network.

## Rerun tolerance

The simulator is deterministic given the seed; a clean rerun must give identical rounds for every run and an identical analysis.json.

## Failure handling

A crashed or partial run is kept with its log; a fix goes in AMENDMENT-1.md and a new output directory. Unfinished runs at the cap are reported, never dropped silently. No change to seeds, k or margins after the seal.

## Validation scope

Validates one setting (n = 100, t = 10, two values of k) of our reimplementation. It does not check the paper's Youngest Diffusion numbers (not reproduced with S = 21), Bundle Sampling, n = 1000 or larger networks, or any value of k between 11 and 44.

## Unrun

- The sealed extension: `environment/.venv/bin/python scripts/run_extension.py` then `environment/.venv/bin/python scripts/analyze.py`, through `cd toolkit && python3 -m prt heavy -- <command>`.
- Fig. 5 at full scale (10 runs per point for t = 0 to 10, n = 100 and 1000): not run, outside the quick-depth time box.
- Novelty search for later work on source count and gossip diffusion time: not searched (quick depth).
