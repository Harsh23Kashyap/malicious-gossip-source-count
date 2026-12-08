# Findings

Paper: Minsky and Schneider, "Tolerating malicious gossip", Distributed Computing 16(1), 2003. All results come from our own simulator, written from the paper's pseudocode, because no code was released. Setting for every number below: n = 100 hosts, t = 10 corrupted hosts acting as age-0 sources of a wrong update (the Sect. 5.2 worst case), one gossip partner per host per round, S = 21.

## Primary result

Hybrid Diffusion's advantage over Direct Diffusion depends on the number of uncorrupted source hosts k, which the paper does not state. The mean Hybrid / Direct round ratio was 0.494 at k = 11 (sd 0.035, 20 of 20 seed pairs finished) and 0.670 at k = 44 (sd 0.040, 20 of 20 pairs finished). The difference is 0.176, 95% interval 0.153 to 0.199. The sealed target was a lower bound above 0.05, so the protocol verdict is supported. Evidence label: actual local execution, then separately implemented local validation and clean rerun.

## Control

Direct Diffusion on the same seed, n, t and k. Direct took 149.3 rounds (sd 12.7) at k = 11 and 33.0 rounds (sd 1.9) at k = 44, against Hybrid's 73.5 (sd 5.3) and 22.1 (sd 0.9). Hybrid finished in fewer rounds than Direct in 40 of 40 pairs.

## Mechanism check

The paper says Direct is slow while fewer than half the hosts are updated (Sect. 3.1). The share of Direct's rounds spent before 45 of the 90 uncorrupted hosts accepted was 0.940 at k = 11 and 0.503 at k = 44. It is lower at k = 44, as the protocol required.

## Checks

- An independent validator, which imports none of the producing code, recomputed the endpoint, the interval, the mechanism shares and the stated secondary means from the raw outputs. It matched 8 of 8 seal hashes and 80 of 80 cohort rows, and it rejected 7 of 7 planted corruptions.
- A clean rerun reproduced every compared field for 80 of 80 runs exactly, wall-clock timing excluded.

## What failed

- Youngest Diffusion did not reproduce. The paper reports it close to Direct at n = 100, t = 10 (about 145 rounds, read off Fig. 5). With S = 2t + 1 = 21 ours took over 14,000 rounds in 2 of 3 development runs and did not finish within 20,000 rounds in the third. With S = 84 it took 164 and 175 rounds on 2 seeds. The paper states S only for Fig. 6, so the Fig. 5 runs most likely used a larger S. We did not tune S to match, and Youngest is outside our claim.
- On the development baseline (3 seeds, k = 11), Hybrid / Direct was 0.46, inside our tolerance of 0.2 to 0.5 but above the paper's "approximately one third". Our extension suggests one reason: the ratio moves with k, and the paper does not say which k it used.

## Limits

- One setting only: n = 100, t = 10, k = 11 and k = 44. No value of k between them, no n = 1000 or larger network, and no Bundle Sampling.
- Choices the paper leaves open (k, S, partner sampling) were fixed by us and are stated in PROTOCOL.md. Another reasonable choice could give different ratios.
- The paper's figure values were read visually off a printed plot and are approximate.
- The development slice (5 seeds per k) was seen before the seal, including the direction of the primary endpoint.

## Unrun

- Fig. 5 at full scale (t = 0 to 10, n = 100 and 1000, 10 runs per point).
- Any k other than 11 and 44, and any n other than 100 in the sealed extension.
- A search for later work on source count and gossip diffusion time (not searched at quick depth).
