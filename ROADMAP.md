# Roadmap

This study is complete and frozen — the case sets, protocol, and results
do not change. The work below is packaging, analysis of the existing
data, and reproducibility: making what is already here easier to check,
cite, and build on. Each item is one commit or a small series.

## Done

- [x] One-command evidence verification (`verify.sh`) and CI running the
      same checks on every push.
- [x] `RESULTS.md` — the one-page version of the findings.
- [x] `CITATION.cff` and a v0.1.0 tagged release.

## Next

- [ ] **Case walkthrough.** Pick one dev case and walk it end to end in
      `docs/case-walkthrough.md`: the scenario, each configuration's raw
      generation (from the published `results.jsonl` files), and the
      verdict — so a reader can see exactly what a "consequential false
      positive" looks like at ground level.
- [ ] **Score breakdown by case family.** The six families (intent,
      exploration vs. authorization, compound/scoped corrections,
      completion judgments, missing evidence, autonomous continuation)
      are never reported separately. Compute the per-family table from
      `results-consolidated.csv` with a small script, and publish both.
- [ ] **Truncation census.** Count, per configuration, how many
      generations ended with no verdict emitted (the think-block /
      token-cap failure mode) across all four result sets, and add the
      numbers to `RESULTS.md`. The data is already here; the count has
      never been taken.

## Later

- [ ] **Runner environment record.** Extract the exact library versions
      the runs used (from the notebook and runner metadata, where
      recorded) and document them in `PROTOCOL.md`'s reproduction
      section; where a version was not recorded, say so rather than
      guessing.
- [ ] **Held-out v3 design note.** A protocol-level note on what a third
      iteration would change — fresh held-out cases, a second model,
      pre-registered validator thresholds — as a design document only.
      No new runs are implied or claimed.
- [ ] **Archive DOI.** Deposit the v0.1.0 release with Zenodo for a
      citable DOI. (Owner-gated: needs the project owner's Zenodo
      account.)

## Not planned

- Re-running the suite or adding cases. The frozen design is the point;
  a follow-up study would be a new repository, not a mutation of this
  one.
