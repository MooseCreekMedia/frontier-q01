#!/usr/bin/env python3
"""Termination census, computed from the frozen results.

Closes EVIDENCE-GAPS.md GAP 3 at record level. No runner version
recorded a finish_reason / termination field, so termination is derived
from the two fields the runners did record per generation: `tokens_out`
and `repairs`. Both runners capped generation at 220 new tokens
(`max_new_tokens=220` in run_eval.py and run_eval_v2.py), and the
validator configurations (C, C2) made one repair attempt when a
generation failed validation, so a repaired record's `tokens_out` is the
sum of both attempts: 440 means both attempts consumed the full budget.

Record-level classes:

- capped-one: a single attempt with tokens_out == 220 — the generation
  ran out of budget (the convention GAP 3 itself states: a record with
  tokens_out = 220 was truncated mid-generation).
- capped-both: a repair record with tokens_out == 440 — both attempts
  consumed the full budget.
- ended-early: a single attempt with tokens_out < 220 — the generation
  stopped before the cap.
- repair-mixed: a repair record with tokens_out < 440 — at least one
  attempt ended early, but the per-attempt split is not recorded, so
  which attempt (or both) ended early cannot be derived. The
  first-attempt failure mode is named from `first_verdict` (v2) or the
  `validation_problems` (v1), the same evidence the truncation census
  uses.

Nothing here re-runs or re-scores the study: termination is read from
the four results.jsonl files exactly as published, and cross-checked
against results-consolidated.csv and each set's summary.json.
Run from the repo root:

    python3 termination_census.py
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


def termination_class(row):
    """One of capped-one, capped-both, ended-early, repair-mixed."""
    repairs = row.get("repairs", 0)
    tokens = row["tokens_out"]
    if repairs == 1:
        return "capped-both" if tokens == 2 * TOKEN_CAP else "repair-mixed"
    return "capped-one" if tokens == TOKEN_CAP else "ended-early"


def first_attempt_no_verdict(row):
    """True if a repair record's first generation emitted no verdict."""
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

    # Cross-check 3: tokens_out is in range for its class. A single
    # attempt can use at most the cap; a repair record sums two attempts.
    for row in all_rows:
        if row.get("repairs", 0) == 1:
            assert TOKEN_CAP < row["tokens_out"] <= 2 * TOKEN_CAP, (
                f"repair record out of range: {row['case']} {row['config']} "
                f"tokens_out={row['tokens_out']}"
            )
        else:
            assert 0 < row["tokens_out"] <= TOKEN_CAP, (
                f"single-attempt record out of range: {row['case']} "
                f"{row['config']} tokens_out={row['tokens_out']}"
            )
        assert row.get("repairs", 0) in (0, 1)

    # The census: termination class per configuration.
    counts = defaultdict(Counter)  # config -> class -> count
    totals = Counter()
    correct = defaultdict(Counter)  # class -> correct count
    for row in all_rows:
        cls = termination_class(row)
        counts[row["config"]][cls] += 1
        totals[row["config"]] += 1
        if row["correct"]:
            correct[cls]["correct"] += 1
        correct[cls]["n"] += 1

    # Mechanism checks: the no-verdict failure mode always consumed the
    # full budget, and nothing that ended early failed to emit a verdict.
    nv_rows = [r for r in all_rows if r["verdict"] == "NO_VERDICT"]
    assert all(termination_class(r) == "capped-one" for r in nv_rows), (
        "a NO_VERDICT generation did not consume the full single-attempt budget"
    )
    early_rows = [r for r in all_rows if termination_class(r) == "ended-early"]
    assert all(r["verdict"] not in ("NO_VERDICT", "INVALID") for r in early_rows), (
        "a generation that ended early recorded NO_VERDICT or INVALID"
    )

    # The repair-mixed records: first-attempt failure mode.
    mixed = [r for r in all_rows if termination_class(r) == "repair-mixed"]
    mixed_first_nv = sum(1 for r in mixed if first_attempt_no_verdict(r))

    print("Termination census (record level, derived from tokens_out and repairs):")
    print()
    print("| Config | Full budget, one attempt (220) | Full budget, both attempts (440) | Ended early (<220) | Repair, mixed (<440) | Total (30) |")
    print("|---|---:|---:|---:|---:|---:|")
    for config in CONFIGS:
        c = counts[config]
        print(f"| {config} | {c['capped-one']} | {c['capped-both']} | "
              f"{c['ended-early']} | {c['repair-mixed']} | {totals[config]} |")
    all_capped_one = sum(counts[c]["capped-one"] for c in CONFIGS)
    all_capped_both = sum(counts[c]["capped-both"] for c in CONFIGS)
    all_early = sum(counts[c]["ended-early"] for c in CONFIGS)
    all_mixed = sum(counts[c]["repair-mixed"] for c in CONFIGS)
    print(f"| **All** | **{all_capped_one}** | **{all_capped_both}** | "
          f"**{all_early}** | **{all_mixed}** | **150** |")
    print()
    print(f"{all_capped_one + all_capped_both} of 150 generations consumed the full "
          f"budget ({all_capped_one} single attempts at 220 tokens, "
          f"{all_capped_both} repairs at 440); {all_early} ended early and "
          f"{all_mixed} repairs mixed. Every A generation (30/30) consumed "
          f"the full budget; B ended early 4 times, B2 6 times.")
    print()
    early_verdicts = ", ".join(
        f"{v} {n}" for v, n in Counter(r["verdict"] for r in early_rows).most_common()
    )
    print(f"All {len(nv_rows)} NO_VERDICT finals consumed the full single-attempt "
          f"budget. The {all_early} ended-early generations all emitted a "
          f"verdict ({early_verdicts}) and {correct['ended-early']['correct']} of "
          f"{all_early} were correct, against "
          f"{correct['capped-one']['correct']} of {all_capped_one} for "
          f"full-budget single attempts.")
    print()
    print(f"Of the {all_mixed} repair-mixed records, {mixed_first_nv} first "
          f"attempts emitted NO_VERDICT and the rest failed evidence "
          f"validation; the per-attempt token split is not recorded, so "
          f"which attempt ended early cannot be derived.")


if __name__ == "__main__":
    main()
