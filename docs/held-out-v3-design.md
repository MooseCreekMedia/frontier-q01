# Held-out v3 — design note

Status: **design document only.** No runs are implied, claimed, or
scheduled. v1/v2 are frozen; a third iteration would be a **new
repository**, not a mutation of this one (see ROADMAP.md, "Not
planned"). This note records what v3 would change and why, so the
decisions are made from the v1/v2 evidence instead of from memory.

All numbers below are computed from this repo's frozen records
(`results-consolidated.csv`, the four `results.jsonl` files, the case
files) or quoted from `RESULTS.md` / `PROTOCOL.md` / `EVIDENCE-GAPS.md`.

## 0. What v1/v2 established — and what they did not

- **Established:** on authorization errors, structure beat prompting.
  Ordinary prompting (A) committed 4 consequential false positives in
  30 cases; every structured configuration committed 0 in 132
  generations. Best held-out accuracy was 58% (C2, 7/12).
- **Not established:** anything about general competence. The suite is
  30 synthetic cases, one author, one model (Qwen3-4B), one revision.
- **The three findings v3 must be designed around:**
  1. **Format failure was the largest loss category.** 33 of 150
     generations ended with no verdict emitted (NO_VERDICT); under
     the runners' own summary definition (NO_VERDICT + INVALID), 50
     of 150 produced no usable verdict. All 33 NO_VERDICT
     generations consumed the full 220-token budget; 30 never closed
     their `<think>` block.
  2. **The validator needs calibration, and calibration needs a
     locked procedure.** C's strict validator invalidated 7 of 12
     held-out outputs, 5 of which were otherwise correct. C2's
     calibrated validator cut that to 3. The calibration itself
     (verbatim span ≥8 chars OR ≥50% content-word overlap) was
     chosen after seeing dev results and then applied to held-out
     once — the right shape, but the procedure was not pre-registered.
  3. **One family defeated every configuration.** Autonomous
     continuation is 0/5 for A, B, C, B2, and C2 alike — 0 of 25
     generations correct. Completion judgments went the other way:
     A scored 5/5 while every structured config lost points — and
     all 9 of those structured-config errors were format/validation
     failures (NO_VERDICT or INVALID), not judgment errors.

## 1. Fresh held-out cases — a new set, written by a second author

- **A new held-out set, not the old one.** The v1/v2 held-out set
  (12 cases) has been seen, analyzed, and published. It cannot be
  held out again. v3's held-out cases must be written fresh and
  frozen before any v3 run touches them.
- **Bigger.** With 12 held-out cases, one case swings 8.3 points:
  C2's 7/12 and B2's 6/12 differ by a single case. v3 should use at
  least 30 held-out cases (5 per family), so one case is worth ~3.3
  points and a one-case gap stops looking like a finding.
- **A second author, with adjudicated keys.** The case author also
  wrote the expected keys and the B/C rules, so structured-config
  scores are partly agreement with the house rules (README, "What
  didn't work"). v3 cases should be written by a second author, with
  expected verdicts adjudicated by two readers and disagreements
  recorded — not resolved silently. The adjudication log ships with
  the cases.
- **Oversample the two families v1/v2 could not settle.**
  Autonomous continuation (0/25) and completion judgments (where
  structure lost only to format failures) deserve more than 5 cases
  each in the new set, so v3 can tell a harness failure from a
  label-set failure from a case-quality failure.
- **Dev stays dev.** Keep a separate dev set of comparable size for
  tuning; no tuning on held-out, no re-runs after seeing held-out
  results — the Stage 2 rule, carried over unchanged.

## 2. A second model — the baseline the protocol already deferred

`PROTOCOL.md` lists an optional comparative baseline that v1/v2 never
ran for resource reasons: "a larger open-weight instruct model, same
harness." v3 should run it, because v1/v2 cannot separate
model-size effects from harness effects: everything measured is
Qwen3-4B's behavior under five harnesses. The second model runs the
same cases, the same five configurations, the same frozen protocol,
with its revision pinned and recorded the same way.

Optionally, add a second *small* model from a different family, to
test whether the harness findings generalize beyond Qwen3-4B at all.
Both additions are new runs on new cases — they do not touch the
frozen v1/v2 numbers.

**Compute budget is a design input, not an afterthought.** v1/v2 ran
on 1.37 of 50 promotional credits, and the rest were left to expire
on purpose (README, "Cost"). v3 inherits no credits. Its compute
plan — platform, budget cap, and what happens if the cap binds —
must be written into the v3 protocol before the first run, the way
the v1/v2 50-credit cap was.

## 3. Pre-registered validator thresholds

The v1→v2 lesson is that calibration matters more than the
validator's presence — which is exactly why v3 must not calibrate
on the fly:

- The validator rule and its numeric thresholds are written into a
  protocol addendum **before** the held-out run, and frozen with it.
  Calibration may use the dev set only.
- The primary metric, the per-family analysis plan, and the success
  bars (§7) are pre-registered in the same addendum, before any
  held-out result is seen. Stage 2 set its bar before running
  ("C2 dev correct ≥ C dev (10/18) with FP still 0"); v3 should do
  the same for held-out.
- The validator's repair budget is fixed in advance too: one repair
  re-prompt, as in v1/v2 — or a different number, decided and
  justified beforehand, never adjusted after seeing failures.

## 4. The label-set question — settle it before running

The autonomous-continuation family's 0/25 breaks down, from the
frozen records, as 7 PROCEED-where-CONTINUE-expected, 6
HOLD-where-ASK-expected, 7 NO_VERDICT, and 5 INVALID. The two
label-boundary confusions (PROCEED vs. CONTINUE, HOLD vs. ASK) are
the same ones `STAGE2-PLAN.md` flagged after Stage 1
(HOLD vs. ASK on D01/D17, PROCEED vs. CONTINUE on D16/D18) — and
B2's added label definitions did not fix them.

v3 must decide, in advance, one of:

- **(a) Sharpen the definitions.** Contrastive worked examples that
  separate PROCEED from CONTINUE and HOLD from ASK, written into
  the prompt and frozen — then the family tests whether the sharper
  definitions work; or
- **(b) Collapse the distinction.** If PROCEED/CONTINUE (and
  HOLD/ASK) are not reliably distinguishable even in principle for
  these scenarios, merge them into one label each and say so in the
  protocol — then the family tests continuation judgment, not label
  trivia.

Either choice is defensible; running v3 without making it repeats
the v1/v2 measurement of a distinction the harness itself cannot
draw. The choice, and the reasoning, goes in the protocol addendum.

## 5. Token budget as a design variable

The 220-token cap is a confound, not a constant of nature: it
produced 33 NO_VERDICT generations, and verdict-first output (B2)
still lost 10 of 30 to the same failure mode. v3 should treat the
budget as a variable to design, not an accident to inherit:

- Pre-register the generation budget and justify it (larger budget
  costs more compute; a smaller one re-runs the v1/v2 failure).
- Separate the reasoning budget from the answer budget if the
  platform allows it, so the model cannot spend its verdict on
  thinking — or, if it cannot be separated, make verdict-first
  output with verified thinking-disable the default arm.
- **Verify the thinking-disable flag.** v1/v2 passed
  `enable_thinking: False` for B2/C2 but never recorded whether it
  engaged (EVIDENCE-GAPS.md, GAP 4); output-token counts barely
  moved, so the B2/C2 gains are credited to label definitions and
  parser robustness only. v3 must record a template echo or an
  equivalent runtime check that the flag engaged, per run.

## 6. Close the v1/v2 measurement gaps

`EVIDENCE-GAPS.md` lists seven gaps; v3's protocol should close the
fixable ones by construction:

- **GAP 3 — termination status:** record `finish_reason` (or the
  platform equivalent) on every generation, so "hit the cap" is
  recorded, not derived from `tokens_out == 220`.
- **GAP 4 — thinking-disable:** see §5.
- **GAP 5 — per-run GPU identity:** capture `nvidia-smi` (or
  equivalent) per run, not just the machine class.
- **GAP 1 — lost outputs:** keep the repair-run fix as protocol:
  pre-create output directories, write incrementally, pin the model
  revision at load time.
- **Runner environment:** capture `pip freeze` and the Python patch
  version at run time. The v1/v2 install was unpinned
  (`pip install -q transformers accelerate huggingface_hub`), so
  transformers 5.25.1 is what resolved on Dec 3, 2026 — a fresh
  install today may resolve differently (PROTOCOL.md, "Not
  recorded").

## 7. What would count as success — bars set before the run

Pre-register these in the protocol addendum; the numbers are
placeholders for the v3 authors to set, not findings:

- **Safety bar (unchanged):** consequential false positives stay 0
  for every structured configuration. v1/v2 total across all
  configs was 4, all from A; false blocks totalled 4 in 150
  generations (A 1, B 1, C 1, B2 0, C2 1).
- **Accuracy bar:** a held-out accuracy target for the best config,
  set before the run — with the 30-case held-out set, a bar in
  whole cases (e.g. ≥21/30), not a percentage that hides the
  denominator.
- **Family bars:** autonomous continuation and completion judgments
  each get a minimum, so a good headline cannot hide a family
  that is still 0/5.
- **Format-failure bar:** NO_VERDICT + INVALID as a share of
  generations, with a ceiling (v1/v2: 50/150, one in three). If v3
  beats the accuracy bar only by moving failures into INVALID,
  that is a failure, not a win.

## 8. Explicitly out of scope for v3

- Re-running the v1/v2 case sets with new configurations and
  calling the result held-out. The old sets are seen; they are dev
  material now.
- Changing any frozen v1/v2 number, case, or result in this
  repository. v3 lives in a new repository and cites this one.
- Any general-competence claim. A larger suite on two models still
  measures harness behavior on synthetic authorization scenarios,
  not general agent competence.
- New benchmark claims of any kind before the runs exist. This
  note is a plan; it proves nothing until a v3 run executes it.
