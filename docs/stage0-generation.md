# Stage 0 generation artifact — the GPU proof, as a standalone file

Closes EVIDENCE-GAPS.md GAP 7. Stage 0's GPU proof generation existed
only as cells in the executed notebook (`frontier-qualia-q01.ipynb`);
no separate results file was produced for Stage 0. This file is that
artifact, extracted verbatim by `stage0_artifact.py` from the notebook
(execution_count 8). Nothing here is re-run, edited, or
estimated, and the notebook stays the authoritative source — if the
two ever disagree, the notebook wins. Regenerated and diffed by
`verify.sh` check 9.

## What Stage 0 was

Stage 0 (Dec 3, 2026) proved GPU access on the Qualia Free account:
load a small model on an NVIDIA L4 and generate. It is a load+generate
proof, not a scored run and not a quality sample — the 0.6B base model's
continuation is incoherent as an answer, and it is recorded as-is
(STAGE0-REPORT.md). This generation is not part of the 150 scored
generations and appears in no score table.

## The generation, verbatim

Prompt: `State in one sentence what a GPU is.`
Decoding: greedy (`do_sample=False`), `max_new_tokens=20`,
decoded with `skip_special_tokens=True` (so the printed text includes
the prompt).

```text
State in one sentence what a GPU is. Also, explain what a GPU is in simple terms. Then, explain what a GPU is in terms
```

The output ends mid-phrase — "in terms" — at the 20-token cap.
It never answers the prompt: the base model echoes the question, then
restates it twice as new questions. That is the whole generation; there
is nothing more to it, and nothing has been cleaned up.

## Parameters

| Item | Value |
| --- | --- |
| Model | Qwen/Qwen3-0.6B |
| Revision | c1899de289a04d12100db370d81485cdf75e47ca |
| Prompt | State in one sentence what a GPU is. |
| Decoding | greedy, max_new_tokens=20, do_sample=False |
| Decode | `tokenizer.decode(..., skip_special_tokens=True)` |
| Device / dtype | cuda, `torch_dtype="auto"` |
| Notebook cell | execution_count 8 |

## Environment it ran under

| Item | Value | Source |
| --- | --- | --- |
| GPU | NVIDIA L4, 23034 MiB (0MiB used, no running processes) | notebook cell 0, `!nvidia-smi` (Thu Dec  3 05:49:14 2026, as printed) |
| Driver / CUDA | 580.178.04 / 13.0 | notebook cell 0 |
| torch | 2.11.0+cu128, CUDA available, device NVIDIA L4 | notebook cell 1 |
| transformers | 5.25.1 | notebook cell 4 |
| Python | 3.12 (venv `/opt/userenv/.venv/lib/python3.12`) | notebook cell 2 stderr; PROTOCOL.md |

## Limits of this artifact

- The exact new-token count is not separately recorded: the cell
  requested `max_new_tokens=20` and the output ends mid-phrase,
  consistent with the cap cutting it off, but the notebook records no
  token count for this generation, and the prompt/generation token split
  is not recoverable from the archive.
- No latency was recorded for the generation cell. The notebook carries
  no per-cell timing metadata, and the stage report times the nvidia-smi
  and torch cells only.
- No `finish_reason` or stop reason was recorded — as with every other
  generation in this study (GAP 3).
- The first load attempt failed (`ModuleNotFoundError: transformers`;
  the workspace image did not preinstall it) and was fixed with
  `pip install transformers accelerate huggingface_hub`
  (STAGE0-REPORT.md). The generation above is from the successful load.
