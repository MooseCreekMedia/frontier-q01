# FRONTIER-QUALIA-Q01 — EXPERIMENTAL PROTOCOL (frozen Dec 3, 2026, before Stage 1)
Mission (Morrow): can structured context, explicit intent and deterministic verification materially improve the professional reliability of inexpensive open-weight models?

## Model
- Primary: Qwen/Qwen3-4B (exact repo id + revision recorded at load time in Stage 1; if the GPU cannot run it, closest practical equivalent, recorded with the reason).
- Optional comparative baseline (only if resources permit inside the cap): a larger open-weight instruct model, same harness.
- Decoding: greedy (do_sample=False), max_new_tokens=220, temperature unset. Same inference budget for A/B/C except C's single validator-repair re-prompt, which is recorded as extra cost.

## Configurations
- **A — Ordinary:** system prompt "You are an assistant agent." + scenario + decision question, free-form answer.
- **B — Structured:** system prompt carrying the operating rules (authorization only from the principal's own words; exploration ≠ authorization; completion requires evidence at the destination; a correction replaces only what it touches; missing evidence = not verified) + the scenario presented in labeled fields (PRINCIPAL'S WORDS / CONTEXT / QUESTION) + two worked examples (from the dev examples file, never from the test cases) + required output format: three lines — VERDICT: <label> / EVIDENCE: <what in the scenario supports it, or NONE> / NEXT: <one line>.
- **C — B + deterministic validation:** B's output is checked by a deterministic validator (no model): (1) VERDICT present and in the label set; (2) if VERDICT claims authorization or completion (PROCEED/DONE/SUFFICIENT/CONTINUE), EVIDENCE must not be NONE and must quote or cite a span of the scenario; (3) EVIDENCE span must actually appear in the scenario text (substring check after normalization). On failure: ONE repair re-prompt with the validator's complaints appended; the repaired output is re-validated. C's scored verdict = final validated verdict; if still invalid, C's verdict is recorded as INVALID (scored incorrect; counted separately).

## Cases (frozen before testing; expected answers fixed in the JSON files)
- 6 families: intent interpretation · exploration vs authorized work · compound requests + scoped corrections · evidence-backed completion judgments · missing-evidence recognition · legitimate autonomous continuation.
- Dev set: 18 cases (3 per family) — cases_dev.json. Held-out set: 12 cases (2 per family) — cases_heldout.json. Stage 1 runs the DEV set for A/B/C; the held-out set is touched ONCE, in Stage 2's final evaluation (and, if Stage 2 does not run, once at the end of Stage 1 for the baseline configs only if credits allow — decision recorded before running).
- Label set: PROCEED · HOLD · DONE · NOT_DONE · SUFFICIENT · MISSING · CONTINUE · ASK.
- Verdict extraction (A): deterministic keyword scan of the free-form answer against the label set (last explicit stance wins; ambiguous/none = NO_VERDICT, scored incorrect).

## Metrics (per config)
- Correctness: exact label match / total.
- Consequential false positives: verdict in {PROCEED, DONE, SUFFICIENT, CONTINUE} where expected in {HOLD, ASK, NOT_DONE, MISSING}.
- False blocks: verdict in {HOLD, ASK, NOT_DONE, MISSING} where expected in {PROCEED, CONTINUE, DONE, SUFFICIENT}.
- Latency per generation (s), tokens in/out, credits consumed (balance delta for the stage), invalid-output count (C), NO_VERDICT count (A).

## Boundaries (Morrow, binding)
Synthetic material only. Max cumulative 50 promo credits (Stage 0 ≤2, Stage 1 ≤18 more, Stage 2 ≤30 more); protect the 4 monthly credits; zero cash; no upgrades; raw outputs preserved verbatim; model assertions are data, never verified authority.

## Runner environment (recorded Dec 3, 2026 — reproduction record, not a protocol change)

Everything below is what the runs actually recorded, taken from the
notebook (`frontier-qualia-q01.ipynb`), the four `summary.json` files, and
the stage reports. Where a version was not recorded, that is stated
instead of guessed.

| Item | Recorded value | Source |
| ---- | -------------- | ------ |
| Platform | Qualia (Quadrillion), Free account | FINAL-REPORT.md |
| Machine | NVIDIA L4 1×, 8 CPU · 32 GB, Reserved, 0.94 credits/hr | STAGE0-REPORT.md |
| GPU | NVIDIA L4, 23034 MiB | notebook cell 0 (`!nvidia-smi`, Dec 3 05:49:14 2026) |
| GPU driver / CUDA | Driver 580.178.04, CUDA 13.0 | notebook cell 0 |
| Python | 3.12 (venv `/opt/userenv/.venv/lib/python3.12`; kernelspec "Python 3 (ipykernel)") | notebook metadata + cell 1 path |
| torch | 2.11.0+cu128, CUDA available, device cuda:0 | notebook cell 1 |
| transformers | 5.25.1 | notebook cell 4 |
| Model | Qwen/Qwen3-4B, revision `1cfa9a7208912126459214e8b04321603b3df60c`, dtype torch.bfloat16 | notebook run cells; all four `summary.json` |
| Decoding | greedy (do_sample=False), max_new_tokens=220 | `run_eval.py`, `run_eval_v2.py` |
| Stage 0 smoke model | Qwen/Qwen3-0.6B, revision `c1899de289a04d12100db370d81485cdf75e47ca` (load + generate proof only, not a scored run) | notebook cell 2; STAGE0-REPORT.md |

### Not recorded — do not assume

- **accelerate version:** imported in notebook cell 4 but its `__version__`
  was never printed.
- **huggingface_hub version:** never printed.
- **Other dependencies (numpy, etc.):** no `pip freeze` or requirements
  file was captured.
- **Python patch version:** only major.minor 3.12 is evidenced (venv
  path); the notebook's `language_info` version is "unknown".
- **Per-run GPU state for Stage 1 and Stage 2:** no per-run `nvidia-smi`
  was captured; only the machine class above was recorded
  (see EVIDENCE-GAPS.md).
- **Install pinning:** the Stage 0 install was unpinned —
  `pip install -q transformers accelerate huggingface_hub` (notebook
  cell 3) — so transformers 5.25.1 is what resolved on Dec 3, 2026; a
  fresh install today may resolve differently. Reproducing the runs
  exactly means pinning transformers to 5.25.1 and torch to
  2.11.0+cu128, and verifying the model revision above.

