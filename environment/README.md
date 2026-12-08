# Environment

Setup on a fresh machine (needs uv and Python 3.12 or later):

    cd environment
    uv sync --frozen
    cd ..
    environment/.venv/bin/python -m pytest -q tests

The simulator (src/gossip.py) uses only the Python standard library. uv.lock pins pytest 8.3.4 and its dependencies. The runners in scripts/ also import the `prt` integrity helpers from the toolkit folder two levels above the package, for the seal check and no-overwrite file creation.

Development baseline: `environment/.venv/bin/python scripts/dev_baseline.py` (add `--big` for the n = 1000 slice). Sealed extension, after the seal: `environment/.venv/bin/python scripts/run_extension.py`, then `scripts/analyze.py`.
