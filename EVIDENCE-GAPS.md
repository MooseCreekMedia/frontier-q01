# Q01 EVIDENCE — GAPS AND PROVENANCE NOTES
Compiled Dec 3, 2026 by the Q01 record holder (Ontology seat) for Morrow's attribution closeout. Everything that exists is in this archive, preserved unchanged. What does not exist is named here — nothing below is reconstructed or smoothed over.

## GAP 1 — Stage 1 run 1 raw generations: LOST (executor defect)
The first Stage 1 run (Dec 3, 2026, 12:58–13:14 Bangkok) completed all 54 generations, then the runner crashed writing its output: run_eval.py never created its --out directory (FileNotFoundError: results_dev/results.jsonl). The raw generations, token counts, and summary.json for run 1 were never written and are unrecoverable.
WHAT SURVIVES of run 1, included and labeled: the 54 per-case verdict lines (case, config, verdict, expected, correct, false_positive, false_block, latency) — preserved in the executed notebook (frontier-qualia-q01.ipynb) and transcribed in STAGE1-REPORT.md. The repair run (fixed runner, same cases/prompts/decoding, model revision pinned) reproduced all 54 verdicts identically; its full raws are preserved in results_dev/.

## GAP 2 — Stage 1 run 1 model revision: NOT RECORDED
Run 1's MODEL line read "revision=unknown" (the runner read the wrong attribute). The revision was first pinned in the repair run: Qwen/Qwen3-4B @ 1cfa9a7208912126459214e8b04321603b3df60c. All later runs (repair, Stage 2 dev v2, both held-out runs) record that same revision in their MODEL lines and summary.json files.

## GAP 3 — Generation termination status: NO EXPLICIT FIELD
No runner version recorded a finish_reason / termination field. Termination is inferable only from tokens_out against the 220-token cap in run_eval.py / run_eval_v2.py (a record with tokens_out = 220 was truncated mid-generation; e.g. dev D01 A, whose raw ends mid-sentence inside a <think> block). Any attribution analysis must treat "hit the cap" as derived, not recorded.

## GAP 4 — Whether thinking-disable engaged for B2/C2: NOT RECORDED
run_eval_v2.py passes chat_template_kwargs {"enable_thinking": False} for B2/C2, but no runtime flag or template echo was written to the results. B2/C2 output-token counts are nearly identical to B/C, so engagement is doubtful; the preserved raws (presence/absence of <think> blocks in results_dev_v2/ and results_heldout_v2/) are the only evidence, included as-is for the attribution pass to judge.

## GAP 5 — Per-run GPU identity beyond Stage 0
Stage 0 recorded full nvidia-smi output (NVIDIA L4, driver 580.178.04, CUDA 13.0) in the notebook. Stage 1 and Stage 2 runs recorded only the machine class (L4, 1x, 8 CPU · 32 GB, Reserved, 0.94 credits/hr) and session billing lines; no per-run nvidia-smi or device identifier was captured.

## GAP 6 — Usage-ledger receipts: UI READINGS ONLY
Qualia's Free tier exposes no exportable ledger file. Credit figures in the stage reports are verbatim UI readings (Settings > My usage, Details expanded) taken before/after every stage, with session billing lines from the Compute panel. Those readings are preserved in STAGE0/1/2-REPORT.md; no platform-generated receipt file exists to include.

## GAP 7 — Stage 0 generation artifact
Stage 0's GPU proof generation (Qwen/Qwen3-0.6B @ c1899de289a04d12100db370d81485cdf75e47ca) exists only as cells in the executed notebook; no separate results file was produced for Stage 0.

## NOTE — summary.json "no_verdict" field conflates two classes
In both runner versions, the summary's no_verdict counter increments for NO_VERDICT and INVALID alike. The per-case lines and results.jsonl records carry the true verdict per record; use those, not the summary counter, for attribution.

## PROVENANCE
- Workspace records (results_dev/, results_dev_v2/, results_heldout_v1/, results_heldout_v2/, frontier-qualia-q01.ipynb, and the workspace copies of run_eval.py, run_eval_v2.py, cases_dev.json, cases_heldout.json) were retrieved unchanged from Qualia workspace FRONTIER-QUALIA-Q01 ([hosted workspace ID withheld]) on Dec 3, 2026; their SHA-256 values as computed inside the workspace at retrieval are listed in RETRIEVAL-CHECKSUMS.txt.
- Local records (PROTOCOL.md, STAGE0/1/2 reports, STAGE2-PLAN.md, FINAL-REPORT.md, results-consolidated.csv, QUALIA-CREDITS-VERIFIED-2026-12-02.md, QUALIA-RUN-2026-12-02.md) are the record holder's originals from ~/workspace/ontology-seat/.
- MANIFEST.sha256 covers every regular file in this evidence archive.
