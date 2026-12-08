# validate

validate_extension.py recomputes the primary endpoint, interval, mechanism shares and secondary means from ../results/extension/runs.jsonl without importing any producing module, checks the seal hashes, and runs 7 planted corruptions that must be rejected. Run `python3 -B validate/validate_extension.py --out <new file>`; it refuses to overwrite an existing record.
