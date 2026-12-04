# Q01 STAGE 0 — FEASIBILITY PROOF (Dec 3, 2026, 12:43–12:53 Bangkok) — PASS
Cap: ≤2 promo credits. **Consumed: 0.07.** Cumulative Q01 total: **0.07 / 50.**

## Balance + consumption order (PROVEN)
- Before (12:43): Included 54.00 / Used 0.00 / Left 54.00; "50.00 credits expire Dec 3".
- After (12:53): Included 54.00 / Used 0.07 / Left 53.93; **"49.93 credits expire Dec 3"**.
- The spend drew down the EXPIRING promo bucket (50.00 → 49.93); the 4.00 monthly credits are untouched. **Promo-first consumption order established by direct observation.** Promo-only spending is enforceable in practice: no payment method on file (Plan & billing: Total paid $0.00, Credits bought $0.00), so no cash path exists.

## GPU catalog (credits/hr, Add Compute dialog)
- CPU only: from 0.37 (8 vCPU/32 GB) to 3.82 (64 vCPU/512 GB).
- **L4 24 GB: from 0.94** (1x 8 CPU/32 GB Reserved 0.94; On-demand 1.16; Preemptible 0.70) — larger 1x 1.55/2.35; 2x from 1.39 preemptible; 4x from 3.16 preemptible.
- A100 80 GB: from 2.84 (1x 4 CPU/32 GB).
- **H100 80 GB (from 5.04) and RTX PRO 6000 96 GB (from 5.54): LOCKED on the Free plan** (lock icon, not selectable) — the model-access ceiling of this account.
- Billing: per-minute metering against the hourly rate; kernel "Starting (not billed)" — billing begins at Ready; idle machines are the user's responsibility to stop.

## Spending-limit controls (exist; all unset; nothing changed)
- Workspace budget dialog (per workspace, weekly period) — exists, no budget set; switch "May draw from your compute credits" OFF by default.
- Account cap (weekly, across workspaces) — exists, "No cap set".
- GPU spending permission (Independent mode): **"No limit — start any GPU without asking" is the account's current setting** (flagged Dec 2, confirmed Dec 3). Executor control for Q01 = explicit per-stage node start/stop + balance read before/after every stage; no agent is given standing GPU authority by this experiment.

## GPU execution proof (a dispatched request is not proof — this is execution)
- Workspace: FRONTIER-QUALIA-Q01 — [hosted workspace ID withheld] — notebook `frontier-qualia-q01.ipynb`. (Qualia exposes no separate job ID; the workspace ID + notebook + the usage ledger lines below are the receipts.)
- Machine: L4 1x, 8 CPU · 32 GB, Reserved 0.94 cr/hr. Added 12:46, Ready ~12:47, removed 12:53. Session line: "This session 5m 0.07 credits". Usage ledger: "Dec 3 L4 4m 0.07"; "Compute spend by workspace: FRONTIER-QUALIA-Q01 0.07".
- Cell 1 `!nvidia-smi` (616 ms, 12:47:54): NVIDIA L4, Driver 580.178.04, CUDA 13.0, 23034 MiB, no running processes.
- Cell 2 torch (610 ms, 12:50:02): torch 2.11.0+cu128; cuda.is_available() True; device "NVIDIA L4"; 2048×2048 matmul → torch.Size([2048, 2048]) on cuda:0.
- Cell 3 model load: first attempt failed — `ModuleNotFoundError: transformers` (the workspace image does not preinstall it); `pip install transformers accelerate huggingface_hub` (19.55 s) fixed it. Loaded **Qwen/Qwen3-0.6B, revision c1899de289a04d12100db370d81485cdf75e47ca** on CUDA; greedy 20-token generation completed (verbatim output preserved in the notebook; the 0.6B base model's continuation is incoherent as an answer — recorded as-is; it is a load+generate proof, not a quality sample).
- Stop verified: kernel shut down, L4 removed 12:53, Compute panel back to Workspace CPU only. No machine left running.

## Stage 0 verdict
GPU access ESTABLISHED (L4 + A100 selectable; H100-class locked), promo-only spending ESTABLISHED (promo bucket consumed first, no cash path), rates and limit controls RECORDED. Proceeding to Stage 1 under its 18-credit cap. Running cumulative: 0.07.
