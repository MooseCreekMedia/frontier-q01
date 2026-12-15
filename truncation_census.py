#!/usr/bin/env python3
"""Truncation census, computed from the frozen results.

Counts, per configuration, the generations that ended with no verdict
emitted — the think-block / token-cap failure mode described in
RESULTS.md. A generation counts when its final recorded verdict is
NO_VERDICT. Both runners capped generation at 220 new tokens
(`max_new_tokens=220` in run_eval.py and run_eval_v2.py), so the census
also checks the mechanism: every NO_VERDICT generation should have
consumed the full token budget, and its raw output should open with a
reasoning block.

The validator configurations (C, C2) need one extra step of care. When
a first generation failed validation — including by emitting no
verdict — the runner made one repair attempt; if the repair also
failed validation, the final verdict was recorded as INVALID, not
NO_VERDICT. The runners' own summary.json files define their
`no_verdict` count as NO_VERDICT plus INVALID. This script reproduces
that definition as a cross-check, and separately counts how many
INVALID records began as a NO_VERDICT first attempt (the v2 runner
stores `first_verdict`; the v1 runner records the first attempt's
validation problems, which name NO_VERDICT when that was the failure).

Nothing here re-runs or re-scores the study: verdicts are read from
the four results.jsonl files exactly as published, and cross-checked
against results-consolidated.csv and each set's summary.json.
Run from the repo root:

    python3 truncation_census.py
"""

import csv
import json
import pathlib
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent

CONFIGS = ["A", "B", "C", "B2", "C2"]
TOKEN_CAP = 220  # max_new_tokens in both runners

# (directory, split label used in the CSV, runner label used in the CSV)
SETS = [
    ("results_dev", "dev", "v1"),
    ("results_dev_v2", "dev", "v2"),
    ("results_heldout_v1", "heldout", "v1"),
    ("results_heldout_v2", "heldout", "v2"),
]


def load_sets():
    sets = []
    for dirname, split, runner in SETS:
        rows = [
            json.loads(line)
            for line in (ROOT / dirname / "results.jsonl").read_text().splitlines()
            if line.strip()
        ]
        summary = json.loads((ROOT / dirname / "summary.json").read_text())
        sets.append((dirname, split, runner, rows, summary))
    return sets


def first_attempt_no_verdict(row):
    """True if an INVALID record's first generation emitted no verdict."""
    if row.get("first_verdict") is not None:
        return row["first_verdict"] == "NO_VERDICT"
    return any(
        "verdict 'NO_VERDICT'" in p for p in row.get("validation_problems", [])
    )


def main():
    sets = load_sets()
    all_rows = [row for _, _, _, rows, _ in sets for row in rows]
    assert len(all_rows) == 150, f"expected 150 generations, found {len(all_rows)}"

    # Cross-check 1: the consolidated CSV agrees with the JSONL records.
    csv_rows = list(csv.DictReader((ROOT / "results-consolidated.csv").open()))
    assert len(csv_rows) == 150, f"expected 150 CSV rows, found {len(csv_rows)}"
    jsonl_verdict = {}
    for _, split, runner, rows, _ in sets:
        for row in rows:
            jsonl_verdict[(split, runner, row["case"], row["config"])] = row["verdict"]
    for row in csv_rows:
        key = (row["split"], row["runner"], row["case"], row["config"])
        assert jsonl_verdict[key] == row["verdict"], f"verdict mismatch on {key}"

    # Cross-check 2: each summary.json's no_verdict count is reproduced
    # by the runners' own definition (NO_VERDICT plus INVALID).
    for dirname, _, _, rows, summary in sets:
        for config in {r["config"] for r in rows}:
            counted = sum(
                1
                for r in rows
                if r["config"] == config and r["verdict"] in ("NO_VERDICT", "INVALID")
            )
            assert counted == summary[config]["no_verdict"], (
                f"{dirname}/{config}: counted {counted}, "
                f"summary says {summary[config]['no_verdict']}"
            )

    # The census: final verdict NO_VERDICT, per configuration and split.
    no_verdict = defaultdict(Counter)  # config -> split -> count
    totals = Counter()
    for _, split, _, rows, _ in sets:
        for row in rows:
            totals[row["config"]] += 1
            if row["verdict"] == "NO_VERDICT":
                no_verdict[row["config"]][split] += 1

    # Mechanism check on the NO_VERDICT generations.
    nv_rows = [r for r in all_rows if r["verdict"] == "NO_VERDICT"]
    assert all(r["tokens_out"] == TOKEN_CAP for r in nv_rows), (
        "a NO_VERDICT generation did not consume the full token budget"
    )
    assert all(r["raw"].lstrip().startswith("<think>") for r in nv_rows)
    unclosed = sum(1 for r in nv_rows if "</think>" not in r["raw"])
    ends_at_verdict_label = sum(
        1 for r in nv_rows if r["raw"].rstrip().endswith("VERDICT:")
    )

    # The validator configurations: INVALID records and their first attempts.
    invalid = [r for r in all_rows if r["verdict"] == "INVALID"]
    invalid_first_nv = Counter(
        r["config"] for r in invalid if first_attempt_no_verdict(r)
    )
    invalid_total = Counter(r["config"] for r in invalid)

    print("Final verdict NO_VERDICT (generations that ended with no verdict emitted):")
    print()
    print("| Config | Dev (18) | Held-out (12) | Total (30) |")
    print("|---|---:|---:|---:|")
    for config in CONFIGS:
        d = no_verdict[config]["dev"]
        h = no_verdict[config]["heldout"]
        print(f"| {config} | {d} | {h} | {d + h} |")
    total_nv = sum(no_verdict[c]["dev"] + no_verdict[c]["heldout"] for c in CONFIGS)
    print(f"| **All** | **{sum(no_verdict[c]['dev'] for c in CONFIGS)}** "
          f"| **{sum(no_verdict[c]['heldout'] for c in CONFIGS)}** | **{total_nv}** |")
    print()
    print(f"Mechanism: all {len(nv_rows)} NO_VERDICT generations consumed the full "
          f"{TOKEN_CAP}-token budget and open with a `<think>` block; "
          f"{unclosed} of {len(nv_rows)} never close it. The other "
          f"{len(nv_rows) - unclosed} close the block but still run out of budget "
          f"before a verdict is emitted ({ends_at_verdict_label} of them end "
          f"with the literal text `VERDICT:` and nothing after it).")
    print()
    print("Validator configurations (C, C2) record a failed repair as INVALID, "
          "not NO_VERDICT:")
    for config in ("C", "C2"):
        print(f"- {config}: {invalid_total[config]} INVALID records, of which "
              f"{invalid_first_nv[config]} began as a NO_VERDICT first attempt "
              f"and the rest emitted a verdict that failed evidence validation.")
    print(f"The runners' summary definition (NO_VERDICT + INVALID) gives "
          f"{total_nv + len(invalid)} of 150 generations with no usable verdict.")


if __name__ == "__main__":
    main()
