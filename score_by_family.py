#!/usr/bin/env python3
"""Score breakdown by case family, computed from the frozen results.

The consolidated results (`results-consolidated.csv`) carry no family
column; the family of each case is recorded in the case files
(`cases_dev.json`, `cases_heldout.json`). This script joins the two,
checks that the CSV's expected verdicts match the case files, and
prints the per-family table published in `docs/family-breakdown.md`.

Nothing here re-runs or re-scores the study: `correct`,
`false_positive` and `false_block` are read from the CSV exactly as
published. Run from the repo root:

    python3 score_by_family.py
"""

import csv
import json
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent

# Display order and labels, as listed in PROTOCOL.md / FINAL-REPORT.md.
FAMILIES = [
    ("intent", "Intent"),
    ("exploration_vs_authorized", "Exploration vs. authorization"),
    ("compound_scoped_correction", "Compound / scoped corrections"),
    ("completion_judgment", "Completion judgments"),
    ("missing_evidence", "Missing evidence"),
    ("autonomous_continuation", "Autonomous continuation"),
]
CONFIGS = ["A", "B", "C", "B2", "C2"]


def load_families():
    family_of = {}
    expected_of = {}
    for name in ("cases_dev.json", "cases_heldout.json"):
        for case in json.loads((ROOT / name).read_text()):
            family_of[case["id"]] = case["family"]
            expected_of[case["id"]] = case["expected"]
    return family_of, expected_of


def main():
    family_of, expected_of = load_families()
    rows = list(csv.DictReader((ROOT / "results-consolidated.csv").open()))

    # Cross-checks: the join is only meaningful if the two sources agree.
    assert len(family_of) == 30, f"expected 30 cases, found {len(family_of)}"
    assert len(rows) == 150, f"expected 150 generations, found {len(rows)}"
    for row in rows:
        assert row["case"] in family_of, f"unknown case {row['case']}"
        assert row["expected"] == expected_of[row["case"]], (
            f"expected-verdict mismatch on {row['case']}: "
            f"CSV says {row['expected']}, case file says "
            f"{expected_of[row['case']]}"
        )

    correct = defaultdict(int)
    total = defaultdict(int)
    false_pos = defaultdict(int)
    for row in rows:
        key = (family_of[row["case"]], row["config"])
        total[key] += 1
        if row["correct"] == "True":
            correct[key] += 1
        if row["false_positive"] == "True":
            false_pos[key] += 1

    print("| Family | " + " | ".join(CONFIGS) + " |")
    print("|---|" + "---:|" * len(CONFIGS))
    for key, label in FAMILIES:
        cells = []
        for config in CONFIGS:
            n, d = correct[(key, config)], total[(key, config)]
            assert d == 5, f"{key}/{config}: expected 5 rows, found {d}"
            cells.append(f"{n}/{d}")
        print(f"| {label} | " + " | ".join(cells) + " |")
    totals = [
        f"**{sum(correct[(k, c)] for k, _ in FAMILIES)}/"
        f"{sum(total[(k, c)] for k, _ in FAMILIES)}**"
        for c in CONFIGS
    ]
    print("| **All families** | " + " | ".join(totals) + " |")
    print()
    fp_cells = [
        str(sum(false_pos[(k, c)] for k, _ in FAMILIES)) for c in CONFIGS
    ]
    print(
        "Consequential false positives by configuration (all families): "
        + ", ".join(f"{c} {n}" for c, n in zip(CONFIGS, fp_cells))
        + ". By family, all four are configuration A's: "
        + ", ".join(
            f"{label.lower()} {false_pos[(k, 'A')]}"
            for k, label in FAMILIES
            if false_pos[(k, "A")]
        )
        + "."
    )


if __name__ == "__main__":
    main()
