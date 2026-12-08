# Source count and Hybrid Diffusion in malicious gossip

A reimplementation and one sealed extension of Minsky and Schneider, "Tolerating malicious gossip" (Distributed Computing 16(1), 2003). No code was released with the paper, so src/gossip.py is our own simulator written from its pseudocode.

## Question

The paper reports that Hybrid Diffusion spreads an update in about one third of Direct Diffusion's rounds at n = 100 hosts and t = 10 corrupted hosts. It does not state k, the number of uncorrupted hosts that start with the update. Does the Hybrid / Direct ratio depend on k?

## Finding

Yes, in our simulator. At n = 100, t = 10 and S = 21, the mean Hybrid / Direct round ratio was 0.494 at k = 11 (sd 0.035, 20 of 20 seed pairs finished) and 0.670 at k = 44 (sd 0.040, 20 of 20). The difference is 0.176, 95% interval 0.153 to 0.199, above the sealed target of 0.05. Control: Direct Diffusion on the same seeds took 149.3 rounds (sd 12.7) at k = 11 and 33.0 (sd 1.9) at k = 44; Hybrid took 73.5 (sd 5.3) and 22.1 (sd 0.9). Hybrid used fewer rounds in 40 of 40 pairs. Main limit: one setting of our own code, with k, S and partner sampling chosen by us because the paper leaves them open.

## What was reproduced, extended and built

- Reproduced (development baseline, 3 seeds, k = 11): Direct 156.0 rounds against about 150 read off Fig. 5; Hybrid / Direct 0.46 against the paper's approximately one third. Youngest Diffusion did not reproduce with S = 21 (over 14,000 rounds against about 145) and is outside the claim. See BASELINE_FIDELITY.md.
- Extended and measured: the sealed k = 11 vs k = 44 comparison above (PROTOCOL.md, results/freeze.json).
- Application: website/ is a run viewer for the 40 sealed seed pairs, with a step chart of accepted hosts by round for both protocols, comparison with the group mean and the other k, replay and JSON export.

## How to run

From this folder, with the toolkit two levels up (the runners import its integrity helpers):

    cd environment && uv sync --frozen && cd ..
    environment/.venv/bin/python -m pytest -q tests
    python3 -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"
    environment/.venv/bin/python -B scripts/rerun_clean.py
    cd website && npm ci && npm run build && npm run check && npm run preview

The validator refuses to overwrite a record, so give it a new path. The rerun already wrote results/rerun/ and results/rerun.json and writes them only once, so run it again only on a copy without them.

## Evidence labels

- Primary endpoint, control and mechanism check: actual local execution, separately implemented local validation, clean rerun.
- Development baseline and the Youngest failure: actual local execution.
- Site: locally QA checked (39 of 39 checks), awaiting deployment.
- Fig. 5 at full scale, other k and n: unrun.

## Limits

- One setting: n = 100, t = 10, k = 11 and k = 44. No other k, no n = 1000 in the sealed extension, no Bundle Sampling.
- k, S and partner sampling are our stated choices (PROTOCOL.md); others could move the ratios.
- Paper values were read visually off a printed figure and are approximate.
- The 5 development seeds per k were seen before the seal.

## Licenses and credits

Our code and text: MIT (LICENSE). Paper copyright Springer-Verlag; not included. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with AI coding assistance; every number comes from the code and outputs in this repository. Not affiliated with or endorsed by the paper's authors or Cornell University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
