# Next steps until the FYP-I evaluation (Monday 7 December 2026)

Last updated: 28 November 2026. Tick items off here as they are done. Background: [Router v2 plan](plan_router_v2.md) · [PROGRESS.md](../PROGRESS.md) · [SETUP.md §5a/§5b](../SETUP.md).

## Where we are

- **Built and pushed:** the baseline (one ridge model per tier, frozen v3) is trained, and its results are frozen in [`results/2026-11-26_baseline_per_tier_ridge`](../results/2026-11-26_baseline_per_tier_ridge/README.md).
  - Router v2 (query difficulty + model ability, calibration, quality floor) is built, tested (186 tests) and in the interface.
- **Not done yet:** Router v2 has not been trained. It needs answers from four models of different strength (about 20 GPU hours).
  - The Kaggle run (notebook052aea434b) sat in the GPU queue on 28 November, so the GPU server is the faster route.

## Decisions to make

| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | Train Router v2 before 7 December? | **(a)** on the GPU server now (~14–18 h, one overnight run) · **(b)** pause until after the evaluation · **(c)** "v2-lite" from the 1,764 answers already on the server (CPU only, for a live Calibrate demo, no improvement claim) | (a) if the server is free tonight; otherwise (b), optionally with (c) |
| D2 | Are the Final Report, SRS and SDS due on 7 December? | start ~2 December with the results, or later | If due: start by 2 December at the latest |
| D3 | Grade in parallel on the server? | `OLLAMA_NUM_PARALLEL=4` + judge `--workers 4`: saves ~3 h | yes, if training on the server |

## Team: on the GPU server (if D1 = a)

- [ ] Cancel the queued Kaggle run (notebook052aea434b → ⋯ → Cancel run), so the two runs don't duplicate work.
- [ ] **Step 1: save the baseline's raw files** in the existing checkout (`snapshot_results.py … --include-raw`), then commit and push. This must come first, because training writes a new workload. Commands: SETUP.md §5b.
- [ ] **Step 2: start training** in a separate copy (`D:\SmartRoute\v2-training`, own database), with `run_router_v2_pipeline.py`. Commands: SETUP.md §5b.
  - Keep the PowerShell window open and the machine awake.
  - After 30 minutes, send Claude one progress line (e.g. `100/2580 calls`) for a real finish time.
- [ ] **Step 3: publish** `router_v2.json`, `calibration_bank.json` and `results/` (commit and push), then tell Claude.

Expected time on the RTX 4000 Ada:

| Stage | Time |
|---|---|
| Model downloads (phi4:14b, llama3.2:3b, mistral-small:24b, ~25 GB) | 20–40 min |
| Build the data (120 papers + ~260 general items ≈ 860 questions) | ~15 min |
| Collect answers: gpt-oss:20b, qwen3.5:9b, phi4:14b | ~6–7 h |
| Collect answers: llama3.2:3b | ~45 min |
| Grade: gemma4:26b on all free-form answers, mistral-small:24b on 30% | ~6–7 h (~3–4 h in parallel, D3) |
| Train + calibration bank + snapshot | ~30 min |
| **Total** | **~14–18 h** |

If it stops, rerun the same command; it continues where it stopped.

## Claude: on the laptop (code only)

- [ ] **Evaluation script for E1–E3** (CPU only, reuses the collected answers):
  - E1: v2 against the baseline on the same test split.
  - E2: model swap (inherited weights, cold start, calibrated, full retrain), simulated by holding each collected model out and calibrating it from its validation answers.
  - E3: calibration curve (n = 10 … 100).
  - Paired bootstrap intervals clustered by paper.
- [ ] **Draft `results/PROTOCOL_v2.md`** (metrics, comparisons, stopping rules), for the team to freeze before anyone looks at test results.
- [ ] If D3: add parallel grading to the pipeline.
- [ ] If D1 = c: the "v2-lite" training path from the server's existing answers.
- [ ] When the training output arrives: commit it, check the training report, run E1–E3, and write `results/<date>_router_v2/README.md` against the baseline.
- [ ] Demo checklist for 7 December: which screens to show and in what order, and what to say about baseline vs v2.
- [ ] Reports (Final Report, SRS, SDS), only when the team says so (D2).

## Team: before 7 December

- [ ] Freeze `results/PROTOCOL_v2.md` (read it, agree, commit) **before** E1–E3 run on the test split.
- [ ] Supervisor approval of the OCR scope change (excluded in the proposal, now built).
- [ ] Optional: two raters fill `backend/data/ratings_sheet.csv` (108 blinded answers, on the server) to check the judge against people.
- [ ] Rehearse the demo: chat with route details, privacy refusal and audit log, tier cards and Calibrate, baseline vs v2 results.

## Timeline

| Date | Plan |
|---|---|
| Sat 28 Nov (night) | Server: save the baseline raw files, start training |
| Sun 29 Nov | Training finishes; results pushed. Claude: evaluation script, protocol draft |
| Mon 30 Nov – Tue 1 Dec | Freeze the protocol; run E1–E3; results write-up |
| Wed 2 – Sat 5 Dec | Reports (if due), demo preparation, fixes |
| Sun 6 Dec | Rehearsal |
| **Mon 7 Dec** | **FYP-I evaluation** |

## After the evaluation (FYP-II)

- E4 (quality drop during use), E5 (everyday chat), ablations, EmbedLLM pre-training.
- Real cloud tiers (paid strong model), recalibrating C_ref and L_ref.
- Human ratings at scale; the detector over-blocking decision; Docker, PostgreSQL and OCR on Linux.
