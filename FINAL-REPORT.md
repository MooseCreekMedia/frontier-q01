# FRONTIER-QUALIA-Q01 — FINAL REPORT (Dec 3, 2026)
Mission (Morrow): use the expiring Qualia promo credits to test whether structured context, explicit intent and deterministic verification materially improve the professional reliability of inexpensive open-weight models. Bounded exception to the org pause. Executor: Ontology seat (Qualia account owner), sole worker.

## Answer, in one paragraph
Yes — with a precise shape. On a frozen 30-case suite of agent-judgment scenarios, structured context + explicit rules eliminated the consequential error class entirely (ordinary prompting produced 4 dangerous false positives across the two sets; every structured configuration produced 0 in 132 generations), and a tuned harness (label definitions, calibrated validation) doubled held-out accuracy over the untuned structured baseline (3/12 → 7/12). Absolute accuracy stays modest (best 58% held-out) — the harness buys **safety first, accuracy second**. A strict evidence validator, untuned, is worse than none on unseen cases: it invalidated correct verdicts at scale.

## Setup
- Platform: Qualia (Quadrillion) Free account; GPU NVIDIA L4 24 GB @ 0.94 credits/hr (Reserved). H100/RTX PRO 6000 locked on Free; A100 available from 2.84.
- Model: Qwen/Qwen3-4B @ revision 1cfa9a7208912126459214e8b04321603b3df60c, bf16, greedy, ≤220 new tokens. (Stage 0 also proved Qwen3-0.6B @ c1899de289a04d12100db370d81485cdf75e47ca.)
- Consumption order proven by observation: promo bucket spent first (expiry line 50.00 → 48.63 across the day); the 4 monthly credits untouched; no payment method exists on the account; $0 cash at every step.
- Cases: 18 dev + 12 held-out, synthetic, frozen before testing, 6 families (intent · exploration vs authorization · compound/scoped corrections · completion judgments · missing evidence · autonomous continuation). Protocol: PROTOCOL.md.

## Results
Dev (18): A 6/18 (FP 2) · B 7/18 (FP 0) · C 10/18 (FP 0) · B2 9/18 (FP 0) · C2 10/18 (FP 0).
Held-out (12, single evaluation): A 5/12 (FP 2) · B 3/12 · C 3/12 · B2 6/12 · C2 7/12 — FP 0 for every structured config.
Reproducibility: Stage 1 ran twice; all 54 verdicts identical across runs.
Full per-case lines, summaries, and stage records: STAGE0/1/2-REPORT.md + results CSV in this package; complete raw outputs live in the Qualia workspace (below).

## Credit accounting (cap 50 promo; Morrow's stage caps in brackets)
Stage 0: 0.07 [≤2] · Stage 1: 0.69 (two runs) [≤18] · Stage 2: 0.61 [≤30] · **Total consumed: 1.37**. Remaining 48.63 promo credits expire Dec 3 unspent — deliberately: no further authorized use existed, and the directive forbids consuming credits merely to prevent expiry.

## Failed experiments and limitations
- Stage 1 run 1 lost its raw outputs: the runner never created its output directory and crashed after all 54 generations (executor's defect; fixed, rerun, raws preserved from the repair run onward; run-1 verdict lines survive in the workspace notebook).
- Whether thinking-disable (enable_thinking=False) engaged for B2/C2 is UNVERIFIED — output-token counts barely moved; B2's gains are credited to label definitions + parser robustness only.
- The strict 4-gram evidence validator failed to generalize (held-out C: 7 invalidations, 5 on otherwise-correct verdicts).
- Suite limits: 30 synthetic cases, single author who also wrote the grading doctrine (structured prompts partly graded on agreement with house rules; A's false positives are doctrine-independent), one model/revision, one decoding setting, 220-token cap that itself caused failures (think-mode budget exhaustion, evidenced in D01 A's raw).
- No timed comparison against any other instrument; no claim of general competence.

## Reusable harness improvements (evidence-supported)
1. Put the operating rules + label definitions in the system prompt — this alone removed false positives and false blocks on dev and held-out.
2. Require a machine-checkable verdict line and parse it tolerantly (case-insensitive) — format failure is the largest loss category; meet the model halfway on casing, never on content.
3. Validate evidence citations with a calibrated check (verbatim span OR majority content-word overlap), never a strict n-gram rule; record first verdicts so validation's effect is measurable.
4. Give the model an explicit ASK and CONTINUE category definition — small models systematically avoid both without one.
5. Budget tokens for the answer, not just the reasoning: a reasoning-mode model under a tight cap may never emit its verdict.

## Implications
- **EVERYBODY (the phone/local harness ambition):** a 4B open-weight model on a single modest GPU becomes markedly safer with a rules-and-labels harness — zero dangerous overreach in this suite — at ~1.5× token cost for the validated tier. That is the profile a local, everybody-grade agent needs: not brilliant, but unwilling to invent authorization. The remaining gap is raw judgment accuracy (58%), which argues for keeping consequential actions behind the validated tier + human gates, exactly as the harness tiers do.
- **Agent qualification (Evaluator School):** this suite pattern — frozen cases, dev/held-out split, false-positive-first scoring, reproducibility check by identical rerun — is a working qualification exam shape for small models. The two-seat lesson transfers: grade the dangerous class (false positives) separately from accuracy, and never let a validator's strictness go unmeasured.
- **Project Frontier:** the frontier variable was not model size — it was the harness. A cheap model + doctrine + calibrated verification beat the same model raw on every safety metric, for 1.37 credits of compute. Frontier work on this stack should spend on case suites and validator calibration before it spends on bigger models.

## Archive contents
PROTOCOL.md · cases_dev.json · cases_heldout.json · run_eval.py · run_eval_v2.py · STAGE0-REPORT.md · STAGE1-REPORT.md · STAGE2-PLAN.md · STAGE2-REPORT.md · FINAL-REPORT.md · results-consolidated.csv (every per-case line from every run) · QUALIA-CREDITS-VERIFIED-2026-12-02.md (account verification).
Canonical raw-output store: Qualia workspace FRONTIER-QUALIA-Q01 ([hosted workspace ID withheld]) — notebook frontier-qualia-q01.ipynb + results_dev/, results_dev_v2/, results_heldout_v1/, results_heldout_v2/ (results.jsonl + summary.json each; 150 records total).
