"""Stage 9 wrapper: runs the sealed runner, then the sealed analysis, one gzip receipt per call, progress in JSONL."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OUT = os.path.join(PKG, "results", "extension")
PROGRESS = os.path.join(OUT, "progress.jsonl")
STEPS = (("run_extension", "scripts/run_extension.py"), ("analyze", "scripts/analyze.py"))


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        raise SystemExit(f"seal broken: {broken}")
    os.makedirs(OUT, exist_ok=True)
    started, rc, receipts = stamp(), 0, 0
    for name, rel in STEPS:
        integrity.append_progress(PROGRESS, {"step": name, "event": "start", "at": stamp()})
        rec = integrity.run_with_receipt([PY, os.path.join(PKG, rel)], os.path.join(OUT, "receipts", f"{name}.json.gz"),
                                         cwd=PKG, timeout=3600, inputs=[os.path.join(PKG, rel)])
        receipts += 1
        integrity.append_progress(PROGRESS, {"step": name, "event": "end", "at": stamp(),
                                             "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            rc = rec["returncode"] if rec["returncode"] is not None else 124
            break
    outputs = [os.path.relpath(p, PKG) for p in (
        os.path.join(OUT, "runs.jsonl"), os.path.join(OUT, "analysis.json"), PROGRESS,
        os.path.join(OUT, "receipts", "run_extension.json.gz"), os.path.join(OUT, "receipts", "analyze.json.gz"))
        if os.path.exists(p)]
    record = {"ran": True, "command": "cd toolkit && python3 -m prt heavy -- environment/.venv/bin/python scripts/exec_extension.py"
              " (runs scripts/run_extension.py then scripts/analyze.py)",
              "started": started, "finished": stamp(), "exit_code": rc, "outputs": outputs, "receipts": receipts}
    if rc != 0:
        record["failure_kept"] = True
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))
    return rc


if __name__ == "__main__":
    sys.exit(main())
