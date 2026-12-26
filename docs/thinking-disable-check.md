# Did thinking-disable engage for B2/C2?

Closes EVIDENCE-GAPS.md GAP 4 from the preserved raws. `run_eval_v2.py`
passes `chat_template_kwargs={"enable_thinking": False}` for configs
B2/C2 (`gen(msgs, no_think=cfg in ("B2", "C2"))`, including the repair
attempts), but no runtime flag or template echo was recorded, so
whether the disable actually engaged was left open — the gap note
leaves the raws "for the attribution pass to judge". This is that
judgment, computed by `thinking_disable_check.py` from the four
`results*.jsonl` files (150 generations, cross-checked against
`results-consolidated.csv`).

## The table

| Config | Opens with `<think>` (dev) | Opens with `<think>` (held-out) | Opens (total) | Closes `</think>` | Median think length, chars (closed only) |
|---|---:|---:|---:|---:|---:|
| A | 18/18 | 12/12 | 30/30 | 7 | 908 |
| B | 18/18 | 12/12 | 30/30 | 18 | 885 |
| C | 18/18 | 12/12 | 30/30 | 22 | 871.5 |
| B2 | 18/18 | 12/12 | 30/30 | 21 | 873 |
| C2 | 18/18 | 12/12 | 30/30 | 26 | 859 |

## Finding

**The disable did not engage, as far as the output shows.** Every B2
and C2 generation — 30/30 each, in both splits — still opens with a
`<think>` block, and those blocks are substantial reasoning (median
~860–870 chars where closed, the same range as the thinking-enabled
configs), not empty stubs. B2/C2 even close their think blocks more
often than their B/C counterparts (21 vs 18, 26 vs 22).

## What this means for reading the study

B2/C2 must be read as thinking-enabled runs that differ from B/C by
their prompt and validator, **not** as no-think runs. Any B-vs-B2 or
C-vs-C2 difference is attributable to the prompt/validator change, not
to thinking being switched off — the switch, on this evidence, never
happened.

## Limits of this check

No runtime flag was recorded, so this is output evidence only. It
rules out "the disable engaged and is visible in the output". It
cannot distinguish "the chat template ignored the kwarg" from "the
kwarg never reached the template" — the runner code shows the kwarg
was passed, so the remaining explanations are template/model side.
The gap itself is therefore closed as a question about the preserved
evidence; the underlying template behavior is a property of the
Qwen3-4B chat template as used here, not something this archive can
settle further.
