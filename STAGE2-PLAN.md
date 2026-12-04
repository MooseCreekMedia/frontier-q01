# Q01 STAGE 2 — PLAN (written Dec 3, 2026, after Stage 1 run 1; judged against the repaired Stage 1 dataset)
Gate (Morrow): proceed ONLY if Stage 1 produced valid, measurable results and sufficient promo credits remain. Cap: +30 promo credits (spend reality: each full dev pass costs ~0.35 — the cap is not the binding constraint; time-to-expiry is).

## Highest-impact failure mechanisms from Stage 1 run 1 (dev, Qwen3-4B)
1. Format/extraction failure — B emitted no parseable VERDICT on 6/18; A unparseable 7/18 (A is the baseline condition; not a fix target).
2. Label-boundary confusion — HOLD vs ASK (D01, D17), PROCEED vs CONTINUE (D16, D18), NOT_DONE vs HOLD (D07).
3. Validator friction — C INVALID on 4/18, all affirmative-expected; the strict 4-gram evidence-citation check rejects paraphrase.

## Mechanism update (from the repair run's preserved raws)
D01 A's raw output is one long <think> block cut mid-sentence at the 220-token cap; B averages ~217 output tokens/case — the model spends the whole budget thinking and never lands a verdict. NO_VERDICT is largely a think-mode budget artifact. Added lever: **thinking disabled for B2/C2** (chat template enable_thinking=False) — direct answers, verdict line first, latency should fall sharply.

## Improvements (harness only — context selection / structured output constraints / verification feedback; no training)
- **B2**: B + explicit label definitions (PROCEED vs CONTINUE vs HOLD vs ASK disambiguated in the prompt) + "VERDICT first, no text before it" + case-insensitive, whitespace-tolerant verdict parser (parser robustness is harness, not model charity: the label must still be present).
- **C2**: B2 + calibrated validator — evidence passes on a verbatim quoted span (≥8 chars) from the scenario OR ≥50% content-word (len≥4) overlap with the scenario; NONE still fails affirmative verdicts. First verdict + both validation rounds recorded (first_verdict field) so strict-vs-fallback can be analyzed offline from preserved raws without re-running.

## Runs
1. Dev: B2, C2 over cases_dev.json (run_eval_v2.py) — compare against Stage 1's B/C on the same cases. Success bar set BEFORE the run: C2 dev correct ≥ C dev (10/18) with FP still 0, and NO_VERDICT+INVALID for C2 < C's 4.
2. Held-out, ONE evaluation event: A, B, C, B2, C2 over cases_heldout.json (12 cases × 5 configs), run once, no re-runs after seeing results, no tuning on held-out. A/B/C on held-out are the comparison baselines measured in the same pass.
3. Report: improvements, regressions, added inference cost (C2 repair rate + tokens), per-family breakdown. No general-competence claims — narrow suite, stated as such.
