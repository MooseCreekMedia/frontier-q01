#!/usr/bin/env python3
"""Recompute the headline figures from the frozen records and check them
against the docs that publish them.

Computed from results-consolidated.csv (cross-checked by the sibling
scripts against the four results.jsonl files and summary.json files):
  - the per-configuration score table (dev / held-out correct)
  - consequential false-positive counts (A vs. the structured configs)
  - the structured-generation total (B, C, B2, C2)
  - the C / C2 held-out invalidation counts behind the validator finding

Checked against README.md, RESULTS.md, and docs/held-out-v3-design.md:
the score-table numbers must match, and the "120 generations" phrasing
must be present (the "132 generations" figure that shipped in the Dec 4
reports and the living docs until Dec 24, 2026 is wrong: 4 structured
configurations x 30 cases = 120, not 132).

Run by verify.sh check 6 and by CI. Exits non-zero with a specific
message on any mismatch, so a headline-number drift fails the build.
"""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
CONFIGS = ["A", "B", "C", "B2", "C2"]
STRUCTURED = ["B", "C", "B2", "C2"]

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


def table_rows(path):
    """Score-table rows from a doc: {config: (dev, heldout, false_positives)}.

    Matches rows whose first cell is a config token (A, B, C, B2, C2),
    ignoring bold markers and the differing row labels between docs.
    """
    rows = {}
    for line in pathlib.Path(path).read_text().splitlines():
        if not line.startswith("|"):
            if rows:
                break  # first table block done; later tables (e.g. the
                       # truncation census) are not the score table
            continue
        cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or cells[0].split()[0] not in CONFIGS:
            continue
        if "---" in cells[1]:
            continue
        config = cells[0].split()[0]
        dev = cells[1].split("/")[0]
        heldout = cells[2].split("/")[0]
        rows[config] = (int(dev), int(heldout), int(cells[3]))
    return rows


def main():
    rows = list(csv.DictReader(open(ROOT / "results-consolidated.csv")))
    assert len(rows) == 150, f"expected 150 rows, found {len(rows)}"

    def true(value):
        return str(value).strip().lower() in ("true", "1", "yes")

    computed = {}
    for config in CONFIGS:
        sub = [r for r in rows if r["config"] == config]
        dev = sum(1 for r in sub if r["split"] == "dev" and true(r["correct"]))
        heldout = sum(1 for r in sub if r["split"] == "heldout" and true(r["correct"]))
        fp = sum(1 for r in sub if true(r["false_positive"]))
        computed[config] = (dev, heldout, fp)

    structured_n = sum(1 for r in rows if r["config"] in STRUCTURED)
    structured_fp = sum(
        1 for r in rows if r["config"] in STRUCTURED and true(r["false_positive"])
    )
    c_invalid = sum(
        1
        for r in rows
        if r["config"] == "C" and r["split"] == "heldout" and r["verdict"] == "INVALID"
    )
    c2_invalid = sum(
        1
        for r in rows
        if r["config"] == "C2" and r["split"] == "heldout" and r["verdict"] == "INVALID"
    )

    print("Computed from results-consolidated.csv (150 rows):")
    print("| Config | Dev (18) | Held-out (12) | Consequential false positives |")
    for config in CONFIGS:
        dev, heldout, fp = computed[config]
        print(f"| {config} | {dev}/18 | {heldout}/12 | {fp} |")
    print(f"Structured generations (B, C, B2, C2): {structured_n}")
    print(f"Structured false positives: {structured_fp}")
    print(f"C held-out INVALID: {c_invalid} of 12; C2 held-out INVALID: {c2_invalid} of 12")

    # The score table in both docs must match the computed numbers.
    for doc in ("README.md", "RESULTS.md"):
        published = table_rows(ROOT / doc)
        for config in CONFIGS:
            check(
                published.get(config) == computed[config],
                f"{doc}: {config} row is {published.get(config)}, "
                f"computed {computed[config]}",
            )

    # The denominator: 120, and the wrong 132 must be gone from the living docs.
    readme = (ROOT / "README.md").read_text()
    results = (ROOT / "RESULTS.md").read_text()
    design = (ROOT / "docs" / "held-out-v3-design.md").read_text()
    check("zero false positives in 120 generations" in readme,
          "README.md: 'zero false positives in 120 generations' not found")
    check("positives in 120 generations" in results,
          "RESULTS.md: 'positives in 120 generations' not found")
    check("committed 0 in 120" in design,
          "docs/held-out-v3-design.md: 'committed 0 in 120' not found")
    # The denominator: 120, and the wrong 132 must be gone from the living
    # docs' claims. (README's disclosure bullet quotes the old figure
    # inside quotation marks, so these match the unquoted claim phrasing.)
    for name, text, phrase in (
        ("README.md", readme, "false positives in 132 generations"),
        ("RESULTS.md", results, "positives in 132 generations"),
        ("docs/held-out-v3-design.md", design, "committed 0 in 132"),
    ):
        check(phrase not in text,
              f"{name}: stale '{phrase}' still present")

    # The validator finding's counts must match the frozen records.
    check(c_invalid == 7, f"C held-out INVALID is {c_invalid}, expected 7")
    check(c2_invalid == 3, f"C2 held-out INVALID is {c2_invalid}, expected 3")
    check("invalidated 7 of 12" in results,
          "RESULTS.md: 'invalidated 7 of 12' not found")
    check("invalidations to 3" in results,
          "RESULTS.md: 'invalidations to 3' not found")

    if failures:
        print("\nMISMATCHES:")
        for failure in failures:
            print(f"  - {failure}")
        sys.exit(1)
    print("OK: score table, false positives, 120 structured generations, "
          "and C/C2 invalidation counts match the docs")


if __name__ == "__main__":
    main()
