#!/usr/bin/env python3
"""Extract the Stage 0 GPU proof generation into docs/stage0-generation.md.

Stage 0's generation exists only as cells in the executed notebook
(frontier-qualia-q01.ipynb); no separate results file was produced
for Stage 0 (EVIDENCE-GAPS.md GAP 7). This script reads the notebook
and prints the standalone artifact, verbatim — nothing here is
re-run, edited, or estimated. The notebook stays the authoritative
source; if the two ever disagree, the notebook wins.

Cells are found by content, not by position. Internal cross-checks
fail loudly instead of printing a wrong doc:
  * the generation cell's revision appears in EVIDENCE-GAPS.md,
    STAGE0-REPORT.md, and PROTOCOL.md
  * the decoded output starts with the prompt from the cell source
  * the decoded output ends mid-phrase (no sentence-ending
    punctuation), consistent with the 20-token cap cutting it off
  * torch / transformers / driver / CUDA read from the notebook match
    the values PROTOCOL.md's Runner environment section publishes
  * the Python version comes from the venv path in the generation
    cell's own stderr, and matches PROTOCOL.md

Run from the repo root:
  python3 stage0_artifact.py > docs/stage0-generation.md
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def fail(msg):
    print(f"stage0_artifact.py: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def cell_source(cell):
    return "".join(cell.get("source", []))


def cell_stdout(cell):
    return "".join(
        "".join(o.get("text", []))
        for o in cell.get("outputs", [])
        if o.get("output_type") == "stream" and o.get("name") == "stdout"
    )


def cell_stderr(cell):
    return "".join(
        "".join(o.get("text", []))
        for o in cell.get("outputs", [])
        if o.get("output_type") == "stream" and o.get("name") == "stderr"
    )


def main():
    nb = json.loads((ROOT / "frontier-qualia-q01.ipynb").read_text())
    cells = nb["cells"]

    # --- the generation cell: loads Qwen/Qwen3-0.6B and generates ---
    gen_cells = [
        c
        for c in cells
        if "Qwen/Qwen3-0.6B" in cell_source(c) and "model.generate" in cell_source(c)
    ]
    if len(gen_cells) != 1:
        fail(f"expected exactly 1 Stage 0 generation cell, found {len(gen_cells)}")
    gen = gen_cells[0]
    src = cell_source(gen)
    stdout = cell_stdout(gen)
    stderr = cell_stderr(gen)

    model_id = re.search(r'model_id = "([^"]+)"', src)
    prompt = re.search(r'prompt = "([^"]+)"', src)
    max_tokens = re.search(r"max_new_tokens=(\d+)", src)
    do_sample = re.search(r"do_sample=(\w+)", src)
    revision = re.search(r"^revision: (\S+)$", stdout, re.M)
    if not (model_id and prompt and max_tokens and do_sample and revision):
        fail("could not parse model, prompt, decoding, or revision from the generation cell")
    model_id, prompt = model_id.group(1), prompt.group(1)
    max_tokens, do_sample = max_tokens.group(1), do_sample.group(1)
    revision = revision.group(1)

    # The last stdout stream is "loaded: <model>\n<decoded generation>\n".
    # print() adds the trailing newline; it is not part of the generation.
    last_stdout = "".join(
        "".join(o.get("text", []))
        for o in gen["outputs"]
        if o.get("output_type") == "stream" and o.get("name") == "stdout"
    ).splitlines()
    # Rebuild from the full stdout: the decoded line follows "loaded: ...".
    loaded_idx = next(
        (i for i, line in enumerate(last_stdout) if line.startswith("loaded: ")), None
    )
    if loaded_idx is None or loaded_idx + 1 >= len(last_stdout):
        fail("decoded generation line not found after 'loaded:' in cell output")
    decoded = last_stdout[loaded_idx + 1]
    exec_count = gen.get("execution_count")

    # --- environment cells, found by content ---
    smi_cells = [c for c in cells if cell_source(c).strip() == "!nvidia-smi"]
    torch_cells = [c for c in cells if "torch.__version__" in cell_source(c)]
    tf_cells = [c for c in cells if "transformers.__version__" in cell_source(c)]
    if len(smi_cells) != 1 or len(torch_cells) != 1 or len(tf_cells) != 1:
        fail("environment cells (nvidia-smi / torch / transformers) not found exactly once each")
    smi_out = cell_stdout(smi_cells[0])
    torch_out = cell_stdout(torch_cells[0])
    tf_out = cell_stdout(tf_cells[0])

    driver = re.search(r"Driver Version: (\S+)", smi_out)
    cuda = re.search(r"CUDA Version: (\S+)", smi_out)
    gpu_mem = re.search(r"(\d+MiB) /  23034MiB", smi_out)
    smi_time = smi_out.splitlines()[0].strip() if smi_out else ""
    torch_ver = torch_out.splitlines()[0].strip() if torch_out else ""
    tf_ver = tf_out.splitlines()[0].strip() if tf_out else ""
    py_ver = re.search(r"/python(3\.\d+)/", stderr)
    if not (driver and cuda and torch_ver and tf_ver and py_ver):
        fail("could not parse driver / CUDA / torch / transformers / Python from the notebook")
    driver, cuda = driver.group(1), cuda.group(1)
    py_ver = py_ver.group(1)
    gpu_used = gpu_mem.group(1) if gpu_mem else "0MiB"

    # --- cross-checks against the frozen records ---
    gaps = (ROOT / "EVIDENCE-GAPS.md").read_text()
    stage0 = (ROOT / "STAGE0-REPORT.md").read_text()
    protocol = (ROOT / "PROTOCOL.md").read_text()
    for name, text in (("EVIDENCE-GAPS.md", gaps), ("STAGE0-REPORT.md", stage0),
                       ("PROTOCOL.md", protocol)):
        if revision not in text:
            fail(f"revision {revision} not found in {name}")
    if not decoded.startswith(prompt):
        fail("decoded generation does not start with the prompt from the cell source")
    if decoded[-1] in ".!?":
        fail("decoded generation ends with sentence-ending punctuation, not mid-phrase")
    for value, where in ((torch_ver, "torch"), (tf_ver, "transformers"),
                         (driver, "driver"), (cuda, "CUDA")):
        if value not in protocol:
            fail(f"{where} value {value} from the notebook not found in PROTOCOL.md")
    if py_ver not in protocol:
        fail(f"Python version {py_ver} from the notebook not found in PROTOCOL.md")
    if "23034 MiB" not in stage0:
        fail("GPU memory 23034 MiB from the notebook not found in STAGE0-REPORT.md")
    if "No running processes found" not in smi_out:
        fail("nvidia-smi output does not show 'No running processes found'")

    doc = f"""# Stage 0 generation artifact — the GPU proof, as a standalone file

Closes EVIDENCE-GAPS.md GAP 7. Stage 0's GPU proof generation existed
only as cells in the executed notebook (`frontier-qualia-q01.ipynb`);
no separate results file was produced for Stage 0. This file is that
artifact, extracted verbatim by `stage0_artifact.py` from the notebook
(execution_count {exec_count}). Nothing here is re-run, edited, or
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

Prompt: `{prompt}`
Decoding: greedy (`do_sample={do_sample}`), `max_new_tokens={max_tokens}`,
decoded with `skip_special_tokens=True` (so the printed text includes
the prompt).

```text
{decoded}
```

The output ends mid-phrase — "in terms" — at the {max_tokens}-token cap.
It never answers the prompt: the base model echoes the question, then
restates it twice as new questions. That is the whole generation; there
is nothing more to it, and nothing has been cleaned up.

## Parameters

| Item | Value |
| --- | --- |
| Model | {model_id} |
| Revision | {revision} |
| Prompt | {prompt} |
| Decoding | greedy, max_new_tokens={max_tokens}, do_sample={do_sample} |
| Decode | `tokenizer.decode(..., skip_special_tokens=True)` |
| Device / dtype | cuda, `torch_dtype="auto"` |
| Notebook cell | execution_count {exec_count} |

## Environment it ran under

| Item | Value | Source |
| --- | --- | --- |
| GPU | NVIDIA L4, 23034 MiB ({gpu_used} used, no running processes) | notebook cell 0, `!nvidia-smi` ({smi_time}, as printed) |
| Driver / CUDA | {driver} / {cuda} | notebook cell 0 |
| torch | {torch_ver}, CUDA available, device NVIDIA L4 | notebook cell 1 |
| transformers | {tf_ver} | notebook cell 4 |
| Python | {py_ver} (venv `/opt/userenv/.venv/lib/python{py_ver}`) | notebook cell 2 stderr; PROTOCOL.md |

## Limits of this artifact

- The exact new-token count is not separately recorded: the cell
  requested `max_new_tokens={max_tokens}` and the output ends mid-phrase,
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
"""
    print(doc, end="")


if __name__ == "__main__":
    main()
