#!/usr/bin/env python3
"""Thinking-disable check, computed from the frozen results.

Closes EVIDENCE-GAPS.md GAP 4 from the preserved raws. `run_eval_v2.py`
passes `chat_template_kwargs={"enable_thinking": False}` for configs
B2/C2 (`gen(msgs, no_think=cfg in ("B2", "C2"))`), but no runtime flag
or template echo was recorded, so whether the disable engaged was
left open — "the preserved raws ... are the only evidence, included
as-is for the attribution pass to judge".

This script judges it: for every generation in the four results.jsonl
files, it records whether the raw output opens with a `<think>` block
and whether that block closes. The verdicts are read exactly as
published and cross-checked against results-consolidated.csv.

What it does NOT do: no runtime flag was recorded, so this is output
evidence only. It rules out "the disable engaged and is visible in the
output"; it cannot distinguish "the template ignored the kwarg" from
"the kwarg never reached the template" — the runner code shows the
kwarg was passed, so the remaining explanations are template/model
side. Nothing here re-runs or re-scores the study.

Run from the repo root:

    python3 thinking_disable_check.py
"""

import csv
import json
import pathlib
import statistics
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent

CONFIGS = ["A", "B", "C", "B2", "C2"]
NO_THINK = ["B2", "C2"]  # configs run_eval_v2.py passes enable_thinking=False for

# (directory, split label used in the CSV, runner label used in the CSV)
SETS = [
    ("results_dev", "dev", "v1"),
    ("results_dev_v2", "dev", "v2"),
    ("results_heldout_v1", "heldout", "v1"),
    ("results_heldout_v2", "heldout", "v2"),
]


def main():
    all_rows = []
    per_set = []
    for dirname, split, runner in SETS:
        rows = [
            json.loads(line)
            for line in (ROOT / dirname / "results.jsonl").read_text().splitlines()
            if line.strip()
        ]
        per_set.append((split, rows))
        all_rows.extend(rows)
    assert len(all_rows) == 150, f"expected 150 generations, found {len(all_rows)}"

    # Cross-check: the consolidated CSV agrees with the JSONL records.
    csv_rows = list(csv.DictReader((ROOT / "results-consolidated.csv").open()))
    assert len(csv_rows) == 150, f"expected 150 CSV rows, found {len(csv_rows)}"
    jsonl_verdict = {}
    for dirname, split, runner in SETS:
        rows = [
            json.loads(line)
            for line in (ROOT / dirname / "results.jsonl").read_text().splitlines()
            if line.strip()
        ]
        for row in rows:
            jsonl_verdict[(split, runner, row["case"], row["config"])] = row[
                "verdict"
            ]
    for row in csv_rows:
        key = (row["split"], row["runner"], row["case"], row["config"])
        assert jsonl_verdict[key] == row["verdict"], f"verdict mismatch on {key}"

    # Cross-check: the runner really does pass the disable flag for B2/C2.
    runner = (ROOT / "run_eval_v2.py").read_text()
    assert '"enable_thinking": False' in runner, (
        "run_eval_v2.py no longer passes enable_thinking=False"
    )
    assert 'no_think=cfg in ("B2", "C2")' in runner, (
        "run_eval_v2.py no longer wires the flag to B2/C2"
    )

    # The census: think-block presence per configuration and split.
    opens = defaultdict(lambda: defaultdict(int))  # config -> split -> count
    closes = defaultdict(int)
    think_len = defaultdict(list)  # config -> chars inside closed <think> blocks
    totals = defaultdict(int)
    for split, rows in per_set:
        for row in rows:
            config = row["config"]
            raw = row.get("raw") or ""
            totals[config] += 1
            # A think block, when present, is the whole opening of the raw:
            # no raw in the archive has a <think> anywhere but position 0,
            # and none has more than one.
            assert raw.count("<think>") <= 1, f"{row['case']}/{config}: two <think> opens"
            if "<think>" in raw:
                assert raw.startswith("<think>"), (
                    f"{row['case']}/{config}: <think> not at the start of the raw"
                )
                opens[config][split] += 1
            if "</think>" in raw:
                closes[config] += 1
                think_len[config].append(len(raw.split("</think>", 1)[0]) - len("<think>"))

    print("Think-block presence in the raw generations (the disable flag was")
    print("passed for B2/C2 only):")
    print()
    print("| Config | Opens with `<think>` (dev) | Opens with `<think>` (held-out) | Opens (total) | Closes `</think>` | Median think length, chars (closed only) |")
    print("|---|---:|---:|---:|---:|---:|")
    for config in CONFIGS:
        d = opens[config]["dev"]
        h = opens[config]["heldout"]
        med = statistics.median(think_len[config])
        print(
            f"| {config} | {d}/18 | {h}/12 | {d + h}/30 | {closes[config]} | {med:g} |"
        )
    print()
    for config in NO_THINK:
        total = opens[config]["dev"] + opens[config]["heldout"]
        print(
            f"{config}: {total}/30 generations still open with a <think> block "
            f"despite enable_thinking=False — the disable left no trace in the output."
        )


if __name__ == "__main__":
    main()
