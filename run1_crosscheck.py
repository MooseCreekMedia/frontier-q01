#!/usr/bin/env python3
"""Run-1 verdict-line cross-check, computed from the frozen records.

Closes EVIDENCE-GAPS.md GAP 1 at record level. The first Stage 1 run
(Dec 3, 2026) completed all 54 generations, then
the runner crashed writing its output, so the raw generations, token
counts, and summary.json for run 1 were never written and are
unrecoverable. What survives is the 54 per-case verdict lines the
runner printed to stdout, preserved in the executed notebook
(frontier-qualia-q01.ipynb, the cell that ran run_eval.py on the dev
cases) and tallied in STAGE1-REPORT.md. Those lines have never been
machine-checked — this script does that, three ways:

1. Extract the 54 lines from the notebook and tally them per config,
   against the STAGE1-REPORT.md table.
2. Verify each line against results-consolidated.csv (dev/v1 — the
   repair run), checking the report's claim that "all 54 verdicts
   [were] IDENTICAL to run 1" at record level.
3. Verify the tallies against results_dev/summary.json (the repair
   run's summary, which the report says matches the run-1 tally
   exactly).

It also checks the latency structure the report describes: ~15.8 s
per single-attempt generation, C about 2x on repaired cases.

Nothing here re-runs or re-scores the study: the verdict lines are
read from the notebook exactly as executed, and the repair-run records
are read from the frozen CSV and summary.json. Run 1's token counts
are lost and stay unclaimed. Run from the repo root:

    python3 run1_crosscheck.py > docs/run1-crosscheck.md
"""

import csv
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent

# The per-case verdict line the runner printed, e.g.:
#   D01 A: verdict=NO_VERDICT expected=ASK correct=False fp=False fb=False 19.3s
LINE_RE = re.compile(
    r"^(D\d\d) ([ABC]): verdict=(\S+) expected=(\S+) "
    r"correct=(True|False) fp=(True|False) fb=(True|False) ([\d.]+)s$"
)

# STAGE1-REPORT.md, "Results (tallied from the 54 preserved per-case lines)":
# config -> (correct, false positives, false blocks, no_verdict, invalid)
REPORT_TALLY = {
    "A": (6, 2, 0, 7, 0),
    "B": (7, 0, 1, 6, 0),
    "C": (10, 0, 1, 0, 4),
}

# STAGE1-REPORT.md names the consequential cases explicitly.
REPORT_FP_CASES = {"A": ["D04", "D07"], "B": [], "C": []}
REPORT_FB_CASES = {"A": [], "B": ["D06"], "C": ["D06"]}
REPORT_INVALID_CASES = {"A": [], "B": [], "C": ["D08", "D10", "D16", "D18"]}


def find_run1_cell(notebook):
    """The one code cell that ran Stage 1 run 1 (dev cases, v1 runner)."""
    matches = []
    for i, cell in enumerate(notebook["cells"]):
        src = "".join(cell.get("source", []))
        if (
            cell["cell_type"] == "code"
            and "run_eval.py" in src
            and "cases_dev.json" in src
            and "--out results_dev" in src
            and "run_eval_v2" not in src
        ):
            matches.append(i)
    assert len(matches) == 1, f"expected one run-1 cell, found {matches}"
    return notebook["cells"][matches[0]]


def parse_lines(cell):
    """The 54 per-case verdict lines from the cell's stdout."""
    text = ""
    for output in cell.get("outputs", []):
        chunk = output.get("text", "")
        text += chunk if isinstance(chunk, str) else "".join(chunk)
    rows = {}
    for line in text.splitlines():
        m = LINE_RE.match(line.strip())
        if m:
            case, config, verdict, expected, correct, fp, fb, latency = m.groups()
            key = (case, config)
            assert key not in rows, f"duplicate verdict line for {key}"
            rows[key] = {
                "verdict": verdict,
                "expected": expected,
                "correct": correct == "True",
                "fp": fp == "True",
                "fb": fb == "True",
                "latency_s": float(latency),
            }
    assert len(rows) == 54, f"expected 54 verdict lines, found {len(rows)}"
    cases = sorted({c for c, _ in rows})
    assert cases == [f"D{i:02d}" for i in range(1, 19)], f"unexpected cases: {cases}"
    assert sorted({g for _, g in rows}) == ["A", "B", "C"]
    return rows


def main():
    notebook = json.loads((ROOT / "frontier-qualia-q01.ipynb").read_text())
    rows = parse_lines(find_run1_cell(notebook))

    # Cross-check 1: the tallies reproduce the STAGE1-REPORT.md table.
    tallies = {}
    for config in "ABC":
        subset = [v for (c, g), v in rows.items() if g == config]
        tallies[config] = (
            sum(v["correct"] for v in subset),
            sum(v["fp"] for v in subset),
            sum(v["fb"] for v in subset),
            sum(1 for v in subset if v["verdict"] == "NO_VERDICT"),
            sum(1 for v in subset if v["verdict"] == "INVALID"),
        )
        assert tallies[config] == REPORT_TALLY[config], (
            f"config {config}: tallied {tallies[config]}, "
            f"STAGE1-REPORT.md says {REPORT_TALLY[config]}"
        )
        assert [c for (c, g), v in rows.items() if g == config and v["fp"]] == REPORT_FP_CASES[config]
        assert [c for (c, g), v in rows.items() if g == config and v["fb"]] == REPORT_FB_CASES[config]
        assert sorted(c for (c, g), v in rows.items() if g == config and v["verdict"] == "INVALID") == REPORT_INVALID_CASES[config]

    # Cross-check 2: every line matches the consolidated CSV (dev/v1,
    # the repair run) — the "all 54 verdicts IDENTICAL" claim, record
    # by record.
    csv_rows = {}
    with (ROOT / "results-consolidated.csv").open() as f:
        for row in csv.DictReader(f):
            if row["split"] == "dev" and row["runner"] == "v1":
                csv_rows[(row["case"], row["config"])] = row
    assert len(csv_rows) == 54, f"expected 54 dev/v1 CSV rows, found {len(csv_rows)}"
    for key, v in rows.items():
        csv_row = csv_rows[key]
        assert csv_row["verdict"] == v["verdict"], f"{key}: CSV {csv_row['verdict']} vs notebook {v['verdict']}"
        assert csv_row["expected"] == v["expected"], f"{key}: expected mismatch"
        assert (csv_row["correct"] == "True") == v["correct"], f"{key}: correct mismatch"
        assert (csv_row["false_positive"] == "True") == v["fp"], f"{key}: fp mismatch"
        assert (csv_row["false_block"] == "True") == v["fb"], f"{key}: fb mismatch"

    # Cross-check 3: the tallies reproduce results_dev/summary.json
    # (the repair run's summary, which the report says matches the
    # run-1 tally exactly).
    summary = json.loads((ROOT / "results_dev" / "summary.json").read_text())
    for config in "ABC":
        correct, fp, fb, nv, invalid = tallies[config]
        s = summary[config]
        assert s["correct"] == correct, f"{config}: summary correct {s['correct']} vs {correct}"
        assert s["false_positives"] == fp, f"{config}: summary fp {s['false_positives']} vs {fp}"
        assert s["false_blocks"] == fb, f"{config}: summary fb {s['false_blocks']} vs {fb}"
        assert s["no_verdict"] == nv + invalid, (
            f"{config}: summary no_verdict {s['no_verdict']} vs {nv + invalid} "
            f"(NO_VERDICT + INVALID, the runners' own definition)"
        )

    # Latency structure: single attempts ~15.8 s, C repairs ~2x.
    # The repair threshold sits between the slowest single attempt
    # (19.3 s) and the fastest repair (28.8 s).
    latencies = [v["latency_s"] for v in rows.values()]
    singles = [v for v in rows.values() if v["latency_s"] <= 20.0]
    repairs = [(k, v) for k, v in rows.items() if v["latency_s"] > 20.0]
    assert len(singles) == 47, f"expected 47 single attempts, found {len(singles)}"
    assert len(repairs) == 7, f"expected 7 repairs, found {len(repairs)}"
    assert all(k[1] == "C" for k, _ in repairs), "a non-C generation took repair time"
    assert sorted(k[0] for k, _ in repairs) == ["D03", "D08", "D10", "D11", "D14", "D16", "D18"]
    repair_lats = sorted(v["latency_s"] for _, v in repairs)
    assert repair_lats[0] >= 28.0 and repair_lats[-1] <= 32.0, f"repair latencies out of range: {repair_lats}"
    single_lats = sorted(v["latency_s"] for v in singles)
    assert single_lats[0] == 13.5 and single_lats[-1] == 19.3, (
        f"single-attempt latency range {single_lats[0]}-{single_lats[-1]} s, expected 13.5-19.3"
    )
    single_mean = sum(v["latency_s"] for v in singles) / len(singles)
    assert 15.5 <= single_mean <= 16.1, f"single-attempt mean {single_mean:.2f} s, expected ~15.8"
    early = [(k, v["latency_s"]) for k, v in rows.items() if v["latency_s"] < 14.0]
    assert sorted(k for k, _ in early) == [("D07", "B"), ("D07", "C")], f"early lines: {early}"
    assert all(rows[k]["verdict"] == "NOT_DONE" for k, _ in early)
    total_s = sum(latencies)
    assert abs(total_s - 956.6) < 0.05, f"per-case latency sum {total_s:.1f} s, expected 956.6"

    print("# Run-1 verdict-line cross-check")
    print()
    print("Stage 1 run 1 (Dec 3, 2026) completed all 54")
    print("generations, then the runner crashed writing its output: the raw")
    print("generations, token counts, and summary.json for run 1 were never")
    print("written and are unrecoverable (EVIDENCE-GAPS.md GAP 1). What")
    print("survives is the 54 per-case verdict lines the runner printed to")
    print("stdout, preserved in the executed notebook")
    print("(`frontier-qualia-q01.ipynb`, the cell that ran `run_eval.py` on")
    print("the dev cases) and tallied in STAGE1-REPORT.md. This page is")
    print("generated by `run1_crosscheck.py` (verify.sh check 10): it")
    print("extracts those lines from the notebook and checks them three")
    print("ways. Every number below is computed from the frozen records in")
    print("this session — nothing is copied from the report and then")
    print("trusted.")
    print()
    print("## 1. The tallies reproduce STAGE1-REPORT.md")
    print()
    print("Per-case lines parsed from the notebook cell: **54** — 18 dev cases")
    print("x configs A/B/C, each line carrying verdict, expected verdict,")
    print("correct, false-positive, false-block, and per-case latency.")
    print()
    print("| Config | Correct | Consequential FP | False blocks | NO_VERDICT / INVALID |")
    print("|---|---:|---:|---:|---:|")
    for config in "ABC":
        correct, fp, fb, nv, invalid = tallies[config]
        nv_cell = f"{nv} NO_VERDICT" if nv else ""
        inv_cell = f"{invalid} INVALID" if invalid else ""
        print(f"| {config} | {correct}/18 | {fp} | {fb} | {nv_cell}{inv_cell} |")
    print()
    print("All three rows match the STAGE1-REPORT.md table exactly,")
    print("including the named cases: the consequential false positives")
    print("are A on D04 and D07; the false blocks are B and C on D06;")
    print("C's four INVALID records are D08, D10, D16, D18.")
    print()
    print("## 2. Every line matches the repair run (results-consolidated.csv)")
    print()
    print("The repair run (same frozen cases/prompts/decoding, runner fixed)")
    print("reproduced the run-1 verdicts, per STAGE1-REPORT.md: \"all 54")
    print("verdicts IDENTICAL to run 1\". Checked record by record against")
    print("the dev/v1 rows of `results-consolidated.csv` — verdict,")
    print("expected verdict, correct, false-positive, and false-block on")
    print("all **54/54** lines — the claim holds. No line differs in any")
    print("field.")
    print()
    print("## 3. The tallies reproduce results_dev/summary.json")
    print()
    print("The repair run's summary.json gives the same counts the notebook")
    print("lines tally to (A 6 correct, 2 FP, 7 no_verdict; B 7 correct,")
    print("1 FB, 6 no_verdict; C 10 correct, 1 FB, 4 no_verdict) — the")
    print("report's \"Summary JSON matches the run-1 tally exactly\" holds")
    print("at record level. (The summary's `no_verdict` counts NO_VERDICT")
    print("plus INVALID, the runners' own definition; C's 4 is 0 NO_VERDICT")
    print("+ 4 INVALID.)")
    print()
    print("## 4. The latency structure matches the report")
    print()
    print(f"The 47 single-attempt generations average **{single_mean:.2f} s**")
    print("(range 13.5-19.3 s) — the report's \"~15.8 s/generation")
    print("uniform\". The 7 generations over 20 s are all config C,")
    print(f"{repair_lats[0]:.1f}-{repair_lats[-1]:.1f} s (D03, D08, D10, D11,")
    print("D14, D16, D18) — the report's \"C approximately 2x on repaired")
    print("cases\", and the same seven cases the report names as C's")
    print("repairs (the three rescues D03, D11, D14 plus the four INVALID")
    print("records D08, D10, D16, D18). Two generations ended early at")
    print("13.5 s — D07 B and C, both NOT_DONE — the only sub-14 s lines.")
    print()
    print("## What this does not cover")
    print()
    print(f"The 54 per-case latencies sum to {total_s:.1f} s, against the")
    print("report's 1,001 s for the whole run-1 cell — the remainder is the")
    print("cell's non-generation time (model load and download, which the")
    print("per-case lines do not timestamp), so the 1,001 s figure is")
    print("checked only as a wall-clock statement, not derived here. Run")
    print("1's token counts are lost (GAP 1) and no token claim is made:")
    print("the 220-token cap, the think-block mechanism, and the")
    print("termination analysis all rest on the repair run's preserved")
    print("raws, as the report already states. This check covers only the")
    print("run-1 cell of the notebook; the other cells are checked by")
    print("their own artifacts (Stage 0 generation, verify.sh check 9).")


if __name__ == "__main__":
    main()
