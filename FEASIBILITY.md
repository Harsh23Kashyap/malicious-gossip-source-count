# Feasibility

- Machine: Apple laptop, CPU only, macOS (Darwin 25.6.0).
- Tools: uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv for the package environment. The simulator uses the standard library only; pytest 8.3.4 is the one pinned dependency.
- Install commands actually used: `cd environment && uv lock && uv sync`. Lockfile: environment/uv.lock, sha256 69d2e7e6135678b41c0dc3db4f74e07ad5f2796282e6dbb031f99436a19d4e6a.
- Inputs: no data and no released code. The paper PDF (author copy, sha256 0bb1fe123f726a78ef04d091aa84ed4b9da397eb8e7be022f938f8cabfbfc983) is the only input and is used for reading, not by the code.
- Preflight, 2026-12-06: `environment/.venv/bin/python -m pytest -q tests` passed 8 of 8 tests.
- Measured cost on the development slice: a Direct or Hybrid run at n = 100, t = 10 takes under 0.2 s; Hybrid at n = 1000, t = 10 took 2.7 s; Youngest at n = 1000, t = 10 with S = 21 took 62.9 s because it needed 14,421 rounds. The sealed extension (80 runs of Direct or Hybrid at n = 100) is estimated at under 30 s.
