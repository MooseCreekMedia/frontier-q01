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
#   5. The analysis scripts run and reproduce the tables published in
#      docs/family-breakdown.md and RESULTS.md — running them also
#      executes their internal cross-checks (CSV vs JSONL vs summary.json),
#      so a script/doc drift fails the build instead of staying green
#   6. The headline figures are recomputed from results-consolidated.csv
#      and checked against the docs that publish them
#      (headline_numbers.py): the score table, false-positive counts,
#      the structured-generation total, and the C/C2 held-out
#      invalidation counts — so a headline-number drift fails the build
#   7. The thinking-disable check runs and reproduces the table
#      published in docs/thinking-disable-check.md
#      (thinking_disable_check.py) — running it also executes its
#      internal cross-checks (JSONL vs CSV, the runner still passing
#      the enable_thinking flag for B2/C2), so a script/doc drift
#      fails the build instead of staying green
#   8. The termination census runs and reproduces the table
#      published in docs/termination-census.md and RESULTS.md
#      (termination_census.py) — running it also executes its
#      internal cross-checks (JSONL vs CSV vs summary.json, the
#      tokens_out ranges per class), so a script/doc drift fails
#      the build instead of staying green
#   9. The Stage 0 generation artifact is regenerated from the
#      executed notebook and diffed against
#      docs/stage0-generation.md (stage0_artifact.py) — running it
#      also executes its internal cross-checks (revision against
#      EVIDENCE-GAPS.md / STAGE0-REPORT.md / PROTOCOL.md, decoded
#      output against the cell prompt, environment values against
#      PROTOCOL.md), so a notebook/doc drift fails the build
#      instead of staying green
#  10. The run-1 verdict-line cross-check is regenerated from the
#      executed notebook and diffed against
#      docs/run1-crosscheck.md (run1_crosscheck.py) — running it
#      also executes its internal cross-checks (the 54 notebook
#      lines tallied against STAGE1-REPORT.md, each line matched
#      against results-consolidated.csv dev/v1, the tallies matched
#      against results_dev/summary.json, the latency structure),
#      so a notebook/CSV/doc drift fails the build instead of
#      staying green
#
# The same checks run in CI (.github/workflows/verify.yml).
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1/10 publish manifest =="
sha256sum -c MANIFEST.sha256

echo "== 2/10 results files against the original evidence manifest =="
grep 'results' EVIDENCE-MANIFEST.sha256 > /tmp/q01-results-manifest.sha256
sha256sum -c /tmp/q01-results-manifest.sha256

echo "== 3/10 record counts and JSON validity =="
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

echo "== 4/10 runners compile =="
python3 -m py_compile run_eval.py run_eval_v2.py

echo "== 5/10 analysis scripts reproduce their published tables =="
python3 score_by_family.py > /tmp/q01-family.out
grep '^|' docs/family-breakdown.md > /tmp/q01-family.doc
grep '^|' /tmp/q01-family.out > /tmp/q01-family.gen
diff /tmp/q01-family.doc /tmp/q01-family.gen
python3 truncation_census.py > /tmp/q01-census.out
sed -n '/### The truncation census/,/^The mechanism/p' RESULTS.md | grep '^|' > /tmp/q01-census.doc
grep '^|' /tmp/q01-census.out > /tmp/q01-census.gen
diff /tmp/q01-census.doc /tmp/q01-census.gen
echo "OK: score_by_family.py and truncation_census.py reproduce their published tables"

echo "== 6/10 headline figures recomputed from the frozen records =="
python3 headline_numbers.py

echo "== 7/10 thinking-disable check reproduces its published table =="
python3 thinking_disable_check.py > /tmp/q01-think.out
grep '^|' docs/thinking-disable-check.md > /tmp/q01-think.doc
grep '^|' /tmp/q01-think.out > /tmp/q01-think.gen
diff /tmp/q01-think.doc /tmp/q01-think.gen
echo "OK: thinking_disable_check.py reproduces its published table"

echo "== 8/10 termination census reproduces its published table =="
python3 termination_census.py > /tmp/q01-term.out
grep '^|' docs/termination-census.md > /tmp/q01-term.doc
grep '^|' /tmp/q01-term.out > /tmp/q01-term.gen
diff /tmp/q01-term.doc /tmp/q01-term.gen
sed -n '/### The termination census/,/^## The honest summary/p' RESULTS.md | grep '^|' > /tmp/q01-term-results.doc
diff /tmp/q01-term-results.doc /tmp/q01-term.gen
echo "OK: termination_census.py reproduces its published table"

echo "== 9/10 Stage 0 generation artifact regenerates from the notebook =="
python3 stage0_artifact.py > /tmp/q01-stage0.gen
diff docs/stage0-generation.md /tmp/q01-stage0.gen
echo "OK: stage0_artifact.py reproduces its published artifact"

echo "== 10/10 run-1 verdict-line cross-check regenerates from the notebook =="
python3 run1_crosscheck.py > /tmp/q01-run1.gen
diff docs/run1-crosscheck.md /tmp/q01-run1.gen
echo "OK: run1_crosscheck.py reproduces its published cross-check"

echo "All checks passed."
