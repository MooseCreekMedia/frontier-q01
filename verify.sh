#!/usr/bin/env bash
# One-command verification of everything this repo claims.
#
# Checks, from a fresh clone:
#   1. MANIFEST.sha256          — the report set, as published here
#   2. EVIDENCE-MANIFEST.sha256 — every results file, byte-identical to the
#                                 original evidence export (report files are
#                                 excluded on purpose: four of them carry the
#                                 disclosed workspace-ID redaction and differ
#                                 from the export for exactly that reason)
#   3. Record counts            — 150 generations, 18 dev + 12 held-out cases
#   4. The runners compile
#
# The same checks run in CI (.github/workflows/verify.yml).
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1/4 publish manifest =="
sha256sum -c MANIFEST.sha256

echo "== 2/4 results files against the original evidence manifest =="
grep 'results' EVIDENCE-MANIFEST.sha256 > /tmp/q01-results-manifest.sha256
sha256sum -c /tmp/q01-results-manifest.sha256

echo "== 3/4 record counts and JSON validity =="
python3 - << 'PYEOF'
import json, pathlib
total = 0
for d in ("results_dev", "results_dev_v2", "results_heldout_v1", "results_heldout_v2"):
    lines = pathlib.Path(d, "results.jsonl").read_text().splitlines()
    assert all(json.loads(x) is not None for x in lines if x.strip())
    json.loads(pathlib.Path(d, "summary.json").read_text())
    total += len([x for x in lines if x.strip()])
assert total == 150, f"expected 150 generations, found {total}"
assert len(json.loads(pathlib.Path("cases_dev.json").read_text())) == 18
assert len(json.loads(pathlib.Path("cases_heldout.json").read_text())) == 12
print(f"OK: {total} generations, 18 dev + 12 held-out cases, all JSON parses")
PYEOF

echo "== 4/4 runners compile =="
python3 -m py_compile run_eval.py run_eval_v2.py

echo "All checks passed."
