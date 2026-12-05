# Next steps until the FYP-I evaluation (Monday 7 December 2026)

Last updated: 30 November 2026. Tick items off as they are done. Background: [project record](SmartRoute_Project_Record.md) · [PROGRESS.md](../PROGRESS.md) · [SETUP.md](../SETUP.md).

## Where we are

**Done:**
- **Router v1 baseline** (26 Nov, server): results in [`results/2026-11-26_baseline_per_tier_ridge`](../results/2026-11-26_baseline_per_tier_ridge/README.md).
- **Router v2.0** (29 Nov, Kaggle): trained and evaluated, in [`results/2026-11-29_router_v2`](../results/2026-11-29_router_v2/README.md).
- **Router v2.1** (30 Nov, Kaggle, with the hard set): trained, evaluated and the **default router**, in [`results/2026-11-30_router_v2_hard`](../results/2026-11-30_router_v2_hard/README.md).
- **Evaluation script for E1–E3** (`scripts/evaluate_router_v2.py`), with a breakdown by question type.
- **Interface:** new colours; Routing / Thinking / Writing status; the full stack tested from Kaggle with the laptop frontend.
- **Report and slide content:** [SmartRoute_Report_Content.md](SmartRoute_Report_Content.md) and [SmartRoute_Project_Record.md](SmartRoute_Project_Record.md).

**Decisions taken:**
| # | Decision | Outcome |
|---|---|---|
| D1 | Train Router v2 before 7 December? | Yes, on Kaggle (two runs: v2.0 and v2.1) |
| D2 | Reports due on 7 December? | Content is ready in `docs/`; the Word/PDF documents are built when the team asks |
| D3 | Grade in parallel? | Yes (4 parallel slots, `--workers 4`) |
| — | Harder data? | Added the hard set: QuALITY, FinQA, MATH-500, MMLU-Pro, HumanEval, MBPP |
| — | Protocol document? | Not frozen before the test runs; the evaluation code was committed before the data (`11081ba`), and later changes are reported as post hoc |

## Before 7 December

**Team:**
- [ ] **Demo:** Kaggle backend (Gemini tiers, LLM router, OCR) with the laptop frontend. Follow [demo_runbook.md](demo_runbook.md): one rehearsal run on Sunday, save the calibrated database as a dataset.
- [ ] (superseded by the line above) Decide how the demo runs: the Kaggle backend with the laptop frontend (tested, `kaggle/smartroute_backend.ipynb`), or the GPU server with `scripts/activate_router_v2.py` and Calibrate on the server's strong model (qwen3.6:27b).
- [ ] Supervisor approval of the OCR scope change (excluded in the proposal, now built).
- [ ] Optional: two raters fill `backend/data/ratings_sheet.csv` (108 blinded answers, on the server) to check the judge against people.
- [ ] Build the slides and, if required, the Word reports from the two `docs/` files.
- [ ] **Rehearse the demo:**
  - chat with route details (score table) and the Routing / Thinking / Writing status;
  - a CNIC privacy refusal and the audit log;
  - tier cards and Calibrate;
  - Router v1 vs Router v2.1 results (record §15, chart data §21).

**Claude (when asked):**
- [ ] Word/PDF reports from `docs/SmartRoute_Report_Content.md`.
- [ ] Slides from the project record (charts from §21, diagrams from §22).
- [x] ~~Update the offline jury prototype to the new colours.~~ Replaced by the jury demo (`SmartRoute_Jury_Demo.html`); the old prototype was removed on 5 Dec.
- [ ] Optional, reported as post hoc: cost-versus-quality curves; kNN / MLP / matrix-factorisation baselines; calibration that mixes random questions for unusual models.

## Timeline

| Date | Plan |
|---|---|
| Mon 30 Nov | Router v2.1 trained and evaluated; colours and status; documents written ✓ |
| Tue 1 – Thu 3 Dec | Slides and reports (if required); demo set-up decided and tested |
| Fri 4 – Sat 5 Dec | Fixes, prototype update, supervisor check-in |
| Sun 6 Dec | Rehearsal |
| **Mon 7 Dec** | **FYP-I evaluation** |

## After the evaluation (FYP-II)

- **Real cloud tiers** (a paid strong model): recollect answers, calibrate or retrain Router v2, recalibrate C_ref and L_ref.
- **Further experiments:**
  - E4 (quality drop during use) and E5 (everyday chat);
  - ablations;
  - EmbedLLM pre-training;
  - model-profile starting cards;
  - escalation routing.
- **Privacy and infrastructure:**
  - human ratings at scale;
  - the detector over-blocking decision;
  - Docker, PostgreSQL and OCR on Linux;
  - HTTPS and backups.
