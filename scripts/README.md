# scripts

- dev_baseline.py: development baseline against Fig. 5 (3 seeds; `--big` adds n = 1000).
- run_extension.py and analyze.py: the sealed extension runner and analysis (hashes in ../results/freeze.json). They check the seal before running and never overwrite outputs.
- exec_extension.py: wrapper that ran the two sealed scripts once and wrote ../results/extension-run.json.
- rerun_clean.py: clean rerun into ../results/rerun/ and comparison, writes ../results/rerun.json.

The runners import integrity helpers from the toolkit folder two levels above the package.
