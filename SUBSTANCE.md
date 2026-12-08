# Substance

## What an expert learns

In our reimplementation at n = 100 and t = 10, Hybrid Diffusion's round count relative to Direct Diffusion rises from 0.494 with 11 uncorrupted sources to 0.670 with 44 (difference 0.176, 95% interval 0.153 to 0.199), so the paper's "approximately one third" is tied to a small, unstated source count.

## Strongest objection

The paper does not state k, S or the partner sampling rule for Fig. 5, and our Youngest Diffusion did not reproduce with S = 21, so our simulator may differ from the authors' in ways that also move the ratio; the result covers one setting (n = 100, t = 10, two values of k) of our own code, not the authors' runs.

## Auditor verdict

Accept. All 10 of 10 claims trace to the sealed outputs, the independent validator (23 of 23 checks, 7 of 7 planted corruptions rejected) and the clean rerun (80 of 80 runs identical). The finding is narrow (one n, one t, two values of k, our own simulator) and the package says so in C9 and on the site; that limit is stated, not hidden, so the package is not parked as thin.
