import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import analyze  # noqa: E402
import run_extension  # noqa: E402


def _pkg(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "PROTOCOL.md").write_text("x")
    return pkg


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        run_extension.main(pkg=str(_pkg(tmp_path)), seeds=(1,))


def test_refuses_broken_seal(tmp_path):
    pkg = _pkg(tmp_path)
    run_extension.integrity.seal(str(pkg), ["PROTOCOL.md"])
    (pkg / "PROTOCOL.md").write_text("changed")
    with pytest.raises(SystemExit):
        run_extension.main(pkg=str(pkg), seeds=(1,))


def test_refuses_overwrite(tmp_path, monkeypatch):
    pkg = _pkg(tmp_path)
    run_extension.integrity.seal(str(pkg), ["PROTOCOL.md"])
    monkeypatch.setattr(run_extension, "N", 30)
    monkeypatch.setattr(run_extension, "T", 2)
    monkeypatch.setattr(run_extension, "KS", (3, 6))
    out = run_extension.main(pkg=str(pkg), seeds=(1,))
    assert sum(1 for _ in open(out)) == 4
    with pytest.raises(FileExistsError):
        run_extension.main(pkg=str(pkg), seeds=(1,))


def test_summarize_verdict():
    rows = []
    for k, ratio in ((11, 0.5), (44, 0.7)):
        for seed, jitter in ((1, 0.0), (2, 0.01), (3, -0.01)):
            d = 100
            rows.append({"protocol": "direct", "k": k, "seed": seed, "rounds": d, "accepted_by_round": [0, 30, 60, 90]})
            rows.append({"protocol": "hybrid", "k": k, "seed": seed, "rounds": round(d * (ratio + jitter)),
                         "accepted_by_round": [0, 90]})
    res = analyze.summarize(rows)
    assert res["verdict"].startswith("supported")
    assert abs(res["diff_hi_minus_lo"] - 0.2) < 1e-9
