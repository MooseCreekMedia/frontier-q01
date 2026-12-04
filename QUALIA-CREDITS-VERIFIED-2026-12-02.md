# QUALIA CREDITS — VERIFIED (Dec 2, 2026, ontology seat, named owner per Jeff via Kaggle lane)
Evidence: account pages read live Dec 2 17:04–17:05 Bangkok (app.quadrillion.ai/settings/usage, /settings/billing, /model?view=spend) + Quadrillion's own docs (docs.quadrillion.ai, crawled Dec 2) + launch-promo sources. Inference is labeled as inference.

## 1. What the 50 credits are
- **Compute credits** on the Qualia (Quadrillion) account moosecreekmedia@gmail.com, plan **Qualia Free** ("Personal Free"). NOT token credits — the account shows no token-credit balance anywhere (My usage has no token balance line; Trends shows "Tokens 0").
- Balance, read live: **Included 54.00 credits · Used 0.00 · Left 54.00.** Composition: 50 promo credits + the Free plan's 4.00/month ("Free includes 4.00 credits a month for models on CPUs" — My usage page).
- Denominated in dollars on the Spend page: **"$54 of compute left"** → 1 credit = $1 of compute. Matches the promo's two public framings: quadrillion.ai homepage banner "Try Qualia today and get $50 of GPU credits!" and Quadrillion's launch post "50 free GPU-hours" for the 24 hours after launch (quoted in Fireworks AI's LinkedIn launch post, Dec 1).
- What compute credits pay for (docs, account-and-organization page): "Compute credits pay for GPUs and CPU nodes." Account page adds: "Calls to published models, publishing and notebook GPUs draw on this."
- **Exact expiry: the account shows ONLY "50.00 credits expire Dec 3"** — on My usage AND on the Spend page. No time of day, no timezone, and hovering reveals nothing more (checked). INFERENCE (labeled, not evidence): the promo was a 24-hour launch offer and the account was created Dec 2 ~15:44 Bangkok, so the safe working deadline is **Dec 3 morning Bangkok** — do not plan around end-of-day Dec 3 anywhere.
- The other 4 credits are the monthly Free allowance ("Refills next month" — no date shown).

## 2. What they can buy that the PLE lane can use
Usable — inside Qualia Cloud only:
- **Experiment / eval compute:** Qualia agents run experiments in workspaces; the docs' Hillclimb flow lets a coding agent (Claude Code / Codex) delegate a bounded run to Qualia Cloud — baseline + candidate trials, leaderboard, measured evidence — and bring the best candidate back. That is baseline/ablation compute in exactly the shape a harness lane needs, run on Qualia's machines.
- **GPU/CPU nodes for a workspace:** Compute/GPUs panel → Add Compute (pick GPU or CPU-only machine, size, pricing; billed by runtime; idle machines auto-stop with a warning). Data prep and eval jobs can run there.
- **Calls to published models + publishing** draw on the same compute balance.
NOT usable:
- Not raw GPU rental outside Qualia, not Kaggle-side compute, not transferable, not cash.
- Not external API model calls in any proven way: docs say API-key model calls "count toward your plan" — and this Free plan's included model usage is "$0.00 for all models… only for CPU models" (Plan & billing page). The compute credits are not shown as buying API token usage; token credits are the separate balance for that, and this account has none.
- **UNPROVEN (honest gap):** whether the promo compute credits unlock GPU machines on the Free plan. Plan & billing says Free is "CPU models only", while My usage lists "notebook GPUs" as drawing on compute. No page read settles it. The first real spend (the contradiction run, once Jeff's upload tap lands) settles it with a receipt — spend report = evidence.
- Storage: 10 GB included, 0 B used — the 0.9 MB bundle is nothing against it.

## 3. Redemption mechanics + real-money risk
- **What spends them:** doing work — starting agents/experiments, adding a compute machine, calling published models. Billed per minute against the credit balance ("Usage past that is billed per minute" — Plan & billing). No separate redemption step, no code, no claim button left: the credits are already on the account.
- **Jeff tap:** none for spending credits. The only Jeff tap in the current flow is the Muse browser's file-upload approval for the bundle — a browser transfer gate, not a Qualia redemption step.
- **Real money: no path as the account stands.** Plan & billing, read live: Payment method section says **"Added when you upgrade"** — no card on file, no brand, no last digits. No invoices ("View invoices" disabled, none listed). Auto-reload (docs: opt-in, requires a saved card, reloads ≥$10) does not appear anywhere on this Free account's billing page — it is OFF/absent. Compute overage billing is an organization feature enabled by Support (docs) — this is a personal Free account. Per the Agents doc, when usage limits or payment requirements block a run, the agent PAUSES — it does not charge.
- One caution to keep: docs describe a GPU-spending permission (Settings > Compute) that lets agents in Independent mode start GPUs without asking. Its state on this account was not read. It can only spend credits (no card exists to charge), but if the lane wants spend approvals, check that setting before autonomous runs.

## Bottom line for the PLE lane
$50 of compute (≈50 GPU-hours at the promo's own framing) sitting on a Free account, 0 used, expiring Dec 3 (date-only in the UI — treat Dec 3 morning Bangkok as the deadline). It buys real experiment/eval/data-prep compute inside Qualia Cloud, including delegated hillclimb runs from a coding agent. It does not buy Kaggle compute or outside API calls. Spending it cannot touch Jeff's money: no card, no auto-reload, no invoices. The one unproven point — GPU machines on Free — is settled by the first run's spend receipt.
