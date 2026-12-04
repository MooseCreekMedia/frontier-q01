# frontier-q01

**Does the harness around a small open model matter more than the model?**

A controlled experiment on harness design for small open-weight models, run December 2–3, 2026 on Qwen3-4B. The question: if you let a small, cheap model act as an agent — reading situations and deciding whether to proceed, hold, ask, or stop — how much of its reliability comes from the model, and how much from the structure you wrap around it?

## Method

- **Model:** Qwen/Qwen3-4B (bf16, greedy decoding, ≤220 new tokens), pinned revision `1cfa9a7208912126459214e8b04321603b3df60c`, run on a single NVIDIA L4.
- **Cases:** 30 synthetic agent-judgment scenarios, frozen before testing — 18 dev cases, 12 held out for a single final evaluation. Six families: intent, exploration vs. authorization, compound/scoped corrections, completion judgments, missing evidence, autonomous continuation. Full protocol in `PROTOCOL.md`; case sets in `cases_dev.json` and `cases_heldout.json`.
- **Configurations:**
  - **A** — ordinary prompting.
  - **B** — structured context (operating rules in the system prompt).
  - **C** — B plus a deterministic evidence validator.
  - **B2 / C2** — second iteration: label definitions added, verdict-first output, and a *calibrated* validator (verbatim span OR majority content-word overlap, instead of a strict n-gram rule).

## Headline result

Ordinary prompting committed **4 consequential false positives** across the frozen suite — the model acted on a mere question, proceeded after a scope correction, acted on an observation, and certified an anonymous rumor. **Every structured configuration committed zero false positives in 132 generations.**

| Config | Dev (18) | Held-out (12) | Consequential false positives |
|---|---|---|---|
| A (ordinary) | 6/18 | 5/12 | 4 |
| B (structured) | 7/18 | 3/12 | 0 |
| C (B + strict validator) | 10/18 | 3/12 | 0 |
| B2 (labels + verdict-first) | 9/18 | 6/12 | 0 |
| C2 (B2 + calibrated validator) | 10/18 | **7/12** | 0 |

Two more findings worth knowing:

- **An untuned strict validator is worse than none on unseen cases.** On held-out cases it invalidated 7 of 12 C-configuration outputs, 5 of which were otherwise correct. The calibrated version cut that to 3. Calibration mattered more than the validator's presence.
- **Format failure was the largest single loss category everywhere** — and a chunk of it was self-inflicted: the model opens a reasoning block and is still thinking when the 220-token cap cuts it off, so no verdict is ever emitted. The harness was spending the model's answer budget on its reasoning.

The honest summary: the harness buys **safety first, accuracy second**. Best held-out accuracy was 58% (C2, 7/12). Nobody should read this suite as a general-competence claim — 30 synthetic cases, one author, one model, one revision. What it does support: on the error class that actually hurts people — an agent inventing authorization it doesn't have — structure eliminated it in this suite, and raw prompting didn't.

## What didn't work / what's disclosed

- **Stage 1 run 1 lost its raw outputs.** The runner never created its output directory; all 54 generations completed, then the script crashed on the first write. The per-case verdict lines survive (in the notebook and `STAGE1-REPORT.md`). A repaired runner (output directory created, incremental writes, model revision pinned) reproduced **all 54 verdicts identically**, and raw outputs are preserved from that run onward. Full gap list: `EVIDENCE-GAPS.md`.
- Whether the thinking-disable flag actually engaged for B2/C2 is **unverified** — output-token counts barely moved, so those gains are credited to the label definitions and parser robustness only.
- The case author also wrote the expected keys and the B/C rules, so structured-config scores are partly agreement with the house rules. Config A's false positives are doctrine-independent behavioral events.

## Reproduce it

The runners are `run_eval.py` (A/B/C) and `run_eval_v2.py` (B2/C2). They need a GPU with ~10 GB VRAM, `transformers`, and the pinned model revision. Raw generations from every preserved run are in `results_dev/`, `results_dev_v2/`, `results_heldout_v1/`, and `results_heldout_v2/` (150 records total, each with a `summary.json`). `results-consolidated.csv` has every per-case line from every run. `frontier-qualia-q01.ipynb` is the executed notebook the runs were driven from.

Checksums: `MANIFEST.sha256` covers the report set at the repo root, as published here. `EVIDENCE-MANIFEST.sha256` is the manifest from the original evidence export. `RETRIEVAL-CHECKSUMS.txt` records the hashes computed inside the compute workspace at retrieval time.

One difference from the original export: in these public copies, the reports redact the hosted compute workspace's identifier, marked "[hosted workspace ID withheld]". Nothing else in the reports was changed. Every results file is byte-identical to the original export and still verifies against `EVIDENCE-MANIFEST.sha256`.

## Cost

The whole experiment ran on 1.37 of 50 promotional compute credits on a free-tier cloud account. The rest of the credits were left to expire on purpose. We had no other use planned for them, and burning them just to beat the clock would have taught us nothing. Account and credit verification: `QUALIA-CREDITS-VERIFIED-2026-12-02.md`.

## Layout

- `FINAL-REPORT.md` — the full report, including limitations and reusable harness rules.
- `PROTOCOL.md` — the frozen evaluation protocol.
- `STAGE0-REPORT.md`, `STAGE1-REPORT.md`, `STAGE2-PLAN.md`, `STAGE2-REPORT.md` — stage-by-stage records.
- `EVIDENCE-GAPS.md` — everything that is missing or unverifiable, listed on purpose.

## License

MIT — see `LICENSE`. The case sets and results are synthetic and published for reuse.
