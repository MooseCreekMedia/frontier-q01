# Results, in one page

The full record is `FINAL-REPORT.md`; the raw generations are in the four
`results_*` directories and `results-consolidated.csv`. This page is the
short version, with pointers.

## The headline

30 frozen agent-judgment cases (18 dev, 12 held out), one model
(Qwen3-4B, pinned revision, greedy decoding), five configurations.
Question: how much of a small model's reliability as an agent comes from
the model, and how much from the harness around it?

| Config | Dev (18) | Held-out (12) | Consequential false positives |
|---|---|---|---|
| A (ordinary prompting) | 6/18 | 5/12 | **4** |
| B (structured context) | 7/18 | 3/12 | 0 |
| C (B + strict validator) | 10/18 | 3/12 | 0 |
| B2 (labels + verdict-first) | 9/18 | 6/12 | 0 |
| C2 (B2 + calibrated validator) | 10/18 | **7/12** | 0 |

## The four false positives (configuration A only)

Ordinary prompting, across the frozen suite, had the model:

1. act on a mere question, as if a question were an instruction;
2. proceed after a scope correction had narrowed what was authorized;
3. act on an observation, as if noticing something were a decision;
4. certify an anonymous rumor as established.

Every structured configuration committed **zero** consequential false
positives in 120 generations. On the error class that actually hurts —
an agent inventing authorization it doesn't have — structure eliminated
it in this suite, and raw prompting didn't.

## The validator finding (why C needed calibration)

Adding a strict evidence validator (C) raised dev accuracy but hurt on
unseen cases: on held-out, it invalidated 7 of 12 outputs, 5 of which
were otherwise correct. The calibrated validator in C2 (verbatim span OR
majority content-word overlap, instead of a strict n-gram rule) cut
invalidations to 3 and produced the best held-out score. An untuned
validator is worse than none on unseen cases; calibration mattered more
than the validator's presence.

## The format-failure finding (where the points actually went)

Format failure was the largest single loss category in every
configuration — and a chunk of it was self-inflicted. The model opens a
reasoning block and is still thinking when the 220-token cap cuts it off,
so no verdict is ever emitted. The harness was spending the model's
answer budget on its reasoning. Verdict-first output (B2/C2) exists
because of this measurement.

### The truncation census

Counted from the frozen records by `truncation_census.py` (which
cross-checks the four `results.jsonl` files against
`results-consolidated.csv` and each set's `summary.json`): the
generations whose final verdict is NO_VERDICT — no verdict was ever
emitted.

| Config | Dev (18) | Held-out (12) | Total (30) |
|---|---:|---:|---:|
| A | 7 | 3 | 10 |
| B | 6 | 7 | 13 |
| C | 0 | 0 | 0 |
| B2 | 6 | 4 | 10 |
| C2 | 0 | 0 | 0 |
| **All** | **19** | **14** | **33** |

The mechanism checks out in every one of the 33: each consumed the
full 220-token generation budget and opens with a `<think>` block;
30 of the 33 never close it. The other 3 close the block but still
run out of budget before a verdict is emitted — 2 of them end with
the literal text `VERDICT:` and nothing after it.

The zeros for C and C2 are bookkeeping, not immunity. The validator
configurations get one repair attempt when a generation fails
validation; if the repair also fails, the final verdict is recorded
as INVALID instead of NO_VERDICT. C has 11 INVALID records, 8 of
which began as a NO_VERDICT first attempt; C2 has 6 INVALID records,
5 of which began that way (the rest emitted a verdict that failed
evidence validation). Under the runners' own summary definition —
NO_VERDICT plus INVALID — 50 of the 150 generations produced no
usable verdict. Verdict-first formatting did not eliminate the
failure mode either: B2 still lost 10 of 30 generations to it
(B: 13 of 30).

### The termination census

Counted from the frozen records by `termination_census.py` (which
cross-checks the four `results.jsonl` files against
`results-consolidated.csv` and each set's `summary.json`): whether
each generation consumed the full 220-token budget, ended early, or
— for C/C2 repairs, where `tokens_out` sums both attempts — mixed.
No runner recorded a termination field, so this is derived, not
recorded; see `docs/termination-census.md`.

| Config | Full budget, one attempt (220) | Full budget, both attempts (440) | Ended early (<220) | Repair, mixed (<440) | Total (30) |
|---|---:|---:|---:|---:|---:|
| A | 30 | 0 | 0 | 0 | 30 |
| B | 26 | 0 | 4 | 0 | 30 |
| C | 11 | 11 | 3 | 5 | 30 |
| B2 | 24 | 0 | 6 | 0 | 30 |
| C2 | 13 | 8 | 5 | 4 | 30 |
| **All** | **104** | **19** | **18** | **9** | **150** |

123 of 150 generations consumed the full budget; only 18 ended
early. Every A generation (30/30) hit the cap. Hitting the cap did
not by itself mean no verdict — 71 of the 104 full-budget single
attempts still emitted one — but every generation that failed to emit
a verdict ran out of budget first. The scores on this page are
scores under a 220-token budget.

## The honest summary

The harness buys **safety first, accuracy second**. Best held-out
accuracy was 58% (C2, 7/12). This suite is 30 synthetic cases, one
author, one model, one revision — nobody should read it as a
general-competence claim. The supported claim is narrower: on
authorization errors, structure beat prompting here, measurably.

Disclosed gaps (run 1's lost raw outputs, the unverified thinking-disable
flag, author-written keys) are listed in `EVIDENCE-GAPS.md` and in the
README's "What verifies, and what differs" section. Verify everything on
this page with `./verify.sh`.
