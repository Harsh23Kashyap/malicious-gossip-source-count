# Claims

Every sentence and number intended for the site or the email. Machine-readable copy with evidence pointers: claims.json.

- C1 (separately implemented local validation): At n = 100 and t = 10, the mean Hybrid / Direct round ratio was 0.494 with 11 uncorrupted sources and 0.670 with 44, over 20 seed pairs each. Evidence: results/extension/analysis.json (mean_ratio, n_pairs), results/extension-validation.json.
- C2 (separately implemented local validation): The difference is 0.176, with a 95% interval of 0.153 to 0.199, above the sealed target of 0.05. Evidence: results/extension/analysis.json (diff_hi_minus_lo, ci95), PROTOCOL.md.
- C3 (separately implemented local validation): Direct Diffusion, the control, took 149.3 rounds at k = 11 and 33.0 at k = 44; Hybrid took 73.5 and 22.1. Evidence: results/extension-validation.json, secondary checks.
- C4 (separately implemented local validation): Hybrid finished in fewer rounds than Direct in 40 of 40 pairs. Evidence: results/extension/runs.jsonl, results/extension-validation.json.
- C5 (separately implemented local validation): Direct spent 0.940 of its rounds before half of the 90 uncorrupted hosts accepted at k = 11, and 0.503 at k = 44. Evidence: results/extension/analysis.json (mechanism_early_fraction_direct).
- C6 (clean rerun): A clean rerun reproduced all 80 of 80 runs and the analysis exactly. Evidence: results/rerun.json.
- C7 (separately implemented local validation): The validator rejected 7 of 7 planted corruptions of the outputs. Evidence: results/extension-validation.json (corruption_tests).
- C8 (actual local execution): Youngest Diffusion did not reproduce with S = 21: over 14,000 rounds at n = 100, t = 10, against about 145 read off the paper's Fig. 5. Evidence: BASELINE_FIDELITY.md, results/dev/baseline.jsonl, results/dev/youngest-S-diagnostic.log.
- C9 (locally frozen): Only one setting was tested: n = 100, t = 10, k = 11 and k = 44. Evidence: PROTOCOL.md.
- C10 (actual local execution): On the development baseline at n = 100, t = 10 and k = 11 (3 seeds), Direct took 156.0 rounds against about 150 read off Fig. 5, and the Hybrid / Direct ratio was 0.46 against the paper's approximately one third. Evidence: BASELINE_FIDELITY.md, results/dev/baseline.jsonl.
