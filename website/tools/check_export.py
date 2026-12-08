"""Accept a case export only if it ties back to the published data.json and claims.json.

Usage: python3 website/tools/check_export.py <export.json> (run from the package folder)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def fail(msg):
    print("REJECT", msg)
    sys.exit(1)


def main(path):
    exp = json.load(open(path))
    data_path = os.path.join(HERE, "..", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(HERE, "..", "public", "data.json")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "case"):
        if key not in exp:
            fail(f"missing {key}")
    if exp["data_sha256"] != data["data_sha256"] or exp["package_version"] != data["package_version"]:
        fail("export was made from different data")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp["claim_ids"] or not set(exp["claim_ids"]) <= claim_ids:
        fail("claim ids missing or unknown")
    c = exp["case"]
    match = [d for d in data["cases"] if d["k"] == c.get("k") and d["seed"] == c.get("seed")]
    if len(match) != 1:
        fail("case not found in data.json")
    src = match[0]
    for proto in ("direct", "hybrid"):
        if c.get(f"{proto}_rounds") != src[proto]["rounds"]:
            fail(f"{proto} rounds differ")
    ratio = round(src["hybrid"]["rounds"] / src["direct"]["rounds"], 3)
    if c.get("ratio") != ratio:
        fail(f"ratio {c.get('ratio')} is not {ratio}")
    if c.get("hybrid_faster") != (src["hybrid"]["rounds"] < src["direct"]["rounds"]):
        fail("hybrid_faster flag wrong")
    print(f"ACCEPT case k={c['k']} seed={c['seed']} ratio {ratio}")


if __name__ == "__main__":
    main(sys.argv[1])
