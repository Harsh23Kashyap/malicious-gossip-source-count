# Ideas

## Candidates

1. Source count k and Hybrid's advantage. Hold n = 100 and t = 10, vary k from t + 1 to 4(t + 1). Mechanism: Direct is slow in the early phase (Sect. 3.1), and more sources shorten that phase, so Hybrid's relative gain over Direct should shrink. Cost: under 1 minute of CPU.
2. Sample store size S for Youngest Diffusion. Vary S from 2t + 1 to 8(t + 1) under the worst case. Mechanism: wrong-update samples occupy queue slots. Our development runs already show a large effect, so this mainly documents an unstated setting.
3. Partner reuse. Forbid choosing the same partner twice in a row. Mechanism: the coupon-collector argument in Sect. 4.1 assumes distinct partners; repeats waste rounds for Direct.
4. Path length cap. Reject proposals with paths longer than L (Sect. 5.1 mentions rejecting long paths but not the bound). Measure the diffusion-time cost of message-size bounds.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Malkhi, Mansour and Reiter on direct verification (reference 9 in Minsky and Schneider 2003), whose lower bound for Direct Diffusion already depends on n/k; it does not cover Hybrid Diffusion.

## Chosen hypothesis

Candidate 1. At n = 100 and t = 10 under the Sect. 5.2 worst case, the mean ratio of Hybrid to Direct diffusion rounds is higher at k = 44 than at k = 11 by more than 0.05, because more sources shorten Direct's early phase (fewer than half the uncorrupted hosts accepted), which is the phase Hybrid speeds up. Outcomes that can be told apart: supported (95% interval of the difference above 0.05), tie (interval inside plus or minus 0.05), opposite (interval below minus 0.05), inconclusive (otherwise). Mechanism check: the mean share of Direct's rounds spent before half the uncorrupted hosts accept is lower at k = 44 than at k = 11. If the ratio rises but this share does not fall, the mechanism is not supported.
