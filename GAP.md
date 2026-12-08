# Gap

## Demonstrated

Minsky and Schneider (Distributed Computing 2003) show that gossip with path verification lets uncorrupted hosts accept an update only after t + 1 proposals with disjoint gossip paths, which gives Accept Safety without signatures (Theorem 3.1). Diffusion time is shown by synchronous-round simulation only (Sect. 5.2, Figs. 5 to 9), with corrupted hosts acting as age-0 sources of a wrong update, 10 runs per point. At n = 100 Hybrid Diffusion needs about one third of Direct Diffusion's rounds; from n = 100 to n = 1000 Direct grows nearly tenfold while Hybrid grows by a few rounds. Assumptions: synchrony, full connectivity, authenticated channels, at most t corrupted hosts.

## Reproducible here

Direct and Hybrid Diffusion, reimplemented from the pseudocode, run in seconds on a laptop at n = 100 and n = 1000. On a development slice (BASELINE_FIDELITY.md) Direct at n = 100, t = 10 took 156 rounds (mean of 3) against a visual reading of about 150, and the n = 100 to n = 1000 scaling of both protocols fell inside the tolerance set beforehand. Youngest Diffusion did not reproduce with S = 2t + 1 and is left out of the claim.

## Weakness

- The number of source hosts k used in Figs. 5 to 7 is not stated, and the paper gives no analytic diffusion-time bound (footnote 14). Sect. 3.1 attributes Direct's slowness to the early phase, when fewer than half the hosts are updated, so the size of Hybrid's advantage could depend on k.
- S for the Fig. 5 runs is not stated; our development runs show Youngest Diffusion's rounds change by about two orders of magnitude between S = 21 and S = 84.

## Prior work

Within the paper: Sect. 3.1 cites the lower bound for Direct Diffusion from Malkhi et al. (direct verification, reference 9 in the paper) and its dependence on n/k, Omega(t (n/k)^(1 - 1/2t)). Sect. 6 also discusses the Path Verification protocol of Malkhi, Pavlov and Sella (reference 10), which discards proposals longer than log(n/(t + 1)). The paper does not report diffusion time as a function of k. No later work was searched at quick depth.

## Outcomes

- Useful: the Hybrid / Direct round ratio rises with k by more than 0.05, with the mechanism check showing Direct spends a smaller share of its rounds in the early phase at larger k. This says the "one third" figure is tied to a small k.
- Tie: the ratio changes by less than 0.05 in either direction (95% interval inside plus or minus 0.05).
- Failure: the ratio falls with k, or the interval is too wide to decide.
