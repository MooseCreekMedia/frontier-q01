# Did generations end, or run out of budget?

Closes EVIDENCE-GAPS.md GAP 3 at record level. No runner version
recorded a `finish_reason` / termination field, so termination is
derived from the two fields the runners did record per generation:
`tokens_out` and `repairs`. Both runners capped generation at 220 new
tokens, and the validator configurations (C, C2) made one repair
attempt when a generation failed validation — so a repaired record's
`tokens_out` is the sum of both attempts: 440 means both attempts
consumed the full budget. The table is computed by
`termination_census.py` from the four `results*.jsonl` files (150
generations, cross-checked against `results-consolidated.csv` and each
set's `summary.json`).

## The table

| Config | Full budget, one attempt (220) | Full budget, both attempts (440) | Ended early (<220) | Repair, mixed (<440) | Total (30) |
|---|---:|---:|---:|---:|---:|
| A | 30 | 0 | 0 | 0 | 30 |
| B | 26 | 0 | 4 | 0 | 30 |
| C | 11 | 11 | 3 | 5 | 30 |
| B2 | 24 | 0 | 6 | 0 | 30 |
| C2 | 13 | 8 | 5 | 4 | 30 |
| **All** | **104** | **19** | **18** | **9** | **150** |

## Finding

**123 of 150 generations consumed the full budget.** Only 18 ended
early (stopped before the 220-token cap) and 9 repairs mixed — at
least one attempt ended early, but the split is not recorded (see
Limits). Every A generation (30/30) consumed the full budget; A never
once stopped early. B ended early 4 times, B2 6 times.

Termination tracks the failure mode, not correctness. All 33
NO_VERDICT finals consumed the full single-attempt budget, and the 18
ended-early generations all emitted a verdict (HOLD 10, NOT_DONE 4,
PROCEED 4) — 8 of 18 correct, against 50 of 104 for full-budget single
attempts. Hitting the cap did not by itself mean no verdict: 71 of the
104 full-budget single attempts still emitted one. The cap bit hardest
exactly where the model had nothing to say: every generation that
failed to emit a verdict ran out of budget first.

## What this means for reading the study

The 220-token cap was not a neutral ceiling — it was the binding
constraint on most of the suite. Only 18 of 150 generations finished
on their own terms; the rest were cut off (or, for the 19 repairs at
440, cut off twice). Any comparison between configurations is also a
comparison under the same cap, so the cap itself is a constant — but
the absolute scores are scores-under-a-220-token-budget, and a larger
budget would plausibly change the format-failure counts first. That is
why the held-out v3 design note lists token budget as a design
variable rather than a fixed parameter.

## Limits of this check

This closes GAP 3 as a question about the preserved records, not as a
question about each attempt. For the 9 repair-mixed records, the
per-attempt token split is not in the archive: 7 of the 9 first
attempts emitted NO_VERDICT and 2 failed evidence validation, but how
many tokens each attempt used is unrecorded and is not asserted here.
A second limit is convention, not data: a single attempt with
`tokens_out` exactly 220 is read as "hit the cap", following GAP 3's
own statement. A generation could in principle have ended naturally
on exactly its 220th token; nothing in the archive distinguishes
that case, and the count of such cases, if any, is at most the number
of capped records that emitted a verdict and closed cleanly — which
this check does not attempt to separate.
