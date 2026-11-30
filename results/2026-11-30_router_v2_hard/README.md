# Router v2 with the hard set (30 November 2026)

The 29 November Router v2 ([2026-11-29_router_v2](../2026-11-29_router_v2/README.md)) was trained on questions where all models scored about the same. This run adds about 600 hard items, all graded without judge models, and retrains Router v2 on everything.

## Code, weights and data

| Item | Value |
|---|---|
| Run | Kaggle, T4 ×2, code commit `25cebe4`, continuing from the 29 November output; snapshot [manifest](manifest.json) |
| Router | `backend/artifacts/router_v2.json`, version `v2-2026-11-30-83c41eca`, k = 2 skills, L2 = 0.01 (chosen on validation); now the active Router v2 (the 29 November file is in git history and its results folder) |
| Calibration bank | `backend/artifacts/calibration_bank.json`: 165 validation questions scored automatically (code is never in the bank) |
| Graded answers | 5,792 in all: train 3,476 and validation 1,152 (settings chosen on validation, then refitted on both), test 1,164 held out; 2,839 scored automatically, 2,865 by judges or unit tests, 88 failures |
| Reward | R = 0.5·Q + 0.3·c + 0.2·l, C_ref = $0.0075, L_ref = 10 s, as for the baseline |

| File | SHA-256 |
|---|---|
| `artifacts/router_v2.json` | `5fcd45b13692bd991a19030368eca914286abcd81d8d29d0248a1653826573b7` |
| `artifacts/calibration_bank.json` | `3a5ac4f3ea6d252fe5cbdbf4086e294a6c1d1e6db3d1d78fe5f9092aa86aeff4` |
| `data/hard.jsonl` | `e23da1bf1c89cb1e0f65b67faa7cbecfacea63760c9e7b9a51478eae9eb54909` |
| `data/outcomes_r1.jsonl` | `925b360b56a632b2d6086e0701df1abbecb016448ce6825fe4966e5a9e9d5341` |
| `data/outcomes_r2.jsonl` | `c636169d5f57cf908efb3c5b61da88cc40878f1dfdd3d6d3ecd1eb7f01264a36` |
| `data/code_grades_r1.jsonl` | `02cfb76182078e3c7784416b0367d43403e104973e63ced5037a3619dea93172` |
| `data/code_grades_r2.jsonl` | `ad4f57ae812d3c66f28b9b731e4e8b4b174c6f40a49c6262ee658125de323c3a` |

The outcome files extend the 29 November ones (their first 2,544 and 848 lines are unchanged, byte for byte). [raw/](raw/) holds the new files; the judge grades and the QASPER and general workloads are in [../2026-11-29_router_v2/raw/](../2026-11-29_router_v2/raw/). The evaluation was rerun on the laptop from these files and reproduces exactly.

## The hard set

| Source | Items | What it tests | Graded by |
|---|---|---|---|
| QuALITY (hard subset) | 120 | long articles, tempting wrong options; through SmartRoute's document path | letter |
| FinQA | 120 | financial report text and table, a calculation; through the document path | number within 1% |
| MATH-500 | 100 | competition maths, levels 1–5 | final boxed answer |
| MMLU-Pro | 100 | hard reasoning, 10 options | letter |
| HumanEval | 80 | Python functions | unit tests (sandbox) |
| MBPP | 80 | Python tasks | unit tests (sandbox) |

Quality on the hard set (all splits):

| Source | llama3.2:3b | qwen3.5:9b | phi4:14b | gpt-oss:20b |
|---|---|---|---|---|
| FinQA | 0.40 | **0.77** | 0.65 | 0.62 |
| QuALITY | 0.23 | **0.54** | 0.51 | 0.46 |
| MMLU-Pro | 0.32 | 0.60 | **0.71** | 0.66 |
| MATH-500 | 0.53 | 0.81 | 0.87 | **0.93** |
| HumanEval | 0.59 | 0.82 | 0.82 | **0.95** |
| MBPP | 0.57 | 0.68 | 0.74 | **0.88** |

The models now differ clearly, and each is best somewhere else: qwen on financial and long documents, phi4 on hard multiple choice, gpt-oss on maths and code. llama3.2:3b is far behind everywhere.

## Results

### Predicting answer quality (validation, 1,152 answers)

| Predictor | Log loss | Brier | AUC |
|---|---|---|---|
| Router v2 | **0.613** | **0.172** | 0.665 |
| One ridge model per model (baseline form) | 0.617 | 0.174 | **0.670** |
| Difficulty-blind | 0.630 | 0.179 | 0.591 |

### E1: training lineup (test split, 291 requests)

| Policy | Quality | Cost $/req | Reward | Δ reward vs retrained baseline (95% CI) |
|---|---|---|---|---|
| only local (gpt-oss:20b) | 0.689 | 0 | 0.741 | |
| only cheap (qwen3.5:9b) | 0.633 | 0.00028 | 0.672 | |
| only strong (phi4:14b) | 0.687 | 0.00829 | 0.511 | |
| rules | 0.631 | 0.00122 | 0.660 | |
| baseline: frozen v3 weights from the server | 0.671 | 0.00026 | 0.689 | |
| baseline: per-tier ridge retrained on this data | 0.705 | 0.00015 | **0.759** | |
| **Router v2** | **0.706** | 0.00019 | 0.729 | −0.029 [−0.058, −0.005] |
| oracle (upper bound) | 0.791 | 0.00053 | 0.828 | |

Router v2 against the server's frozen v3 weights: reward +0.041 [+0.010, +0.077] and quality +0.036 [+0.010, +0.064], both significant.

By question type (quality):

| Policy | documents (117) | hard documents (50) | general (52) | hard (72) |
|---|---|---|---|---|
| best single model | 0.634 (cheap) | 0.600 (strong) | 0.844 (local) | 0.806 (local, strong) |
| retrained baseline | 0.638 | 0.580 | **0.858** | 0.792 |
| Router v2 | 0.631 | **0.600** | 0.839 | **0.806** |
| oracle | 0.694 | 0.720 | 0.942 | 0.889 |

### E2: a never-seen model (llama3.2:3b) put into a tier

| Tier | Inherited weights: quality | Router v2, 60 questions: quality (Δ, 95% CI) | Baseline full retrain: quality |
|---|---|---|---|
| local (replaces gpt-oss:20b) | 0.561 | 0.659 (**+0.098** [+0.056, +0.141]) | 0.668 |
| cheap (replaces qwen3.5:9b) | 0.609 | 0.656 (**+0.047** [+0.017, +0.078]) | 0.681 |
| strong (replaces phi4:14b) | 0.705 | 0.710 (+0.004, not significant) | 0.705 |

Reward differences are not significant in any of the three. With only 20–40 calibration questions the cheap-tier swap got worse (quality −0.08 to −0.10, significant); see E3. Full tables: [router_v2_eval.md](router_v2_eval.md).

### E3: calibration questions (test Brier score of a never-seen model's card)

| Held-out model | Prior | 5 questions: informative / random | 60 questions: informative / random | All answers |
|---|---|---|---|---|
| gpt-oss:20b | 0.163 | **0.152** / 0.166 | 0.154 / 0.155 | 0.152 |
| phi4:14b | 0.163 | **0.153** / 0.169 | 0.154 / 0.157 | 0.153 |
| qwen3.5:9b | 0.193 | 0.195 / 0.200 | 0.197 / 0.197 | 0.198 |
| llama3.2:3b | 0.235 | 0.241 / **0.222** | 0.202 / 0.200 | 0.198 |

## How to read these results

1. **The hard set did what it was meant to.** Models now differ by up to 0.4 on a question type, and they specialise, so routing has something to choose. Request difficulty predicts quality (AUC 0.67 against 0.59 for ignoring the request).
2. **Same models (E1):** Router v2 has the highest quality of any router (0.706) and beats the server's frozen weights significantly (+0.041 reward). It is 0.029 below the per-tier ridge retrained on the same data, because it sends 31% of hard questions to qwen3.5:9b, which is good when it finishes but often runs out of tokens on maths and MMLU-Pro (failures 3.8% against 1.4%).
3. **Model swap (E2):** after 60 calibration questions, Router v2 recovers most of what a full retrain gets: +0.098 quality in the local tier (retrain +0.107) and +0.047 in the cheap tier (retrain +0.072). The baseline needs every answer from the new model to retrain; Router v2 needs 60.
4. **Calibration (E3):** for models like the training models, choosing questions by information beats random choice at 5 questions, and 5 questions are already as good as all answers. For a very different model (llama3.2:3b), the informative choice is worse than random below 60 questions, which explains the bad cheap-tier result at 20–40 questions. Use at least 60 questions, or mix random questions in, for unusual models.

## Limits (state them in the report)

- **The "strong" stand-in is not the strongest model.** phi4:14b is best only on MMLU-Pro; the free local gpt-oss:20b is better on maths and code. With the simulated strong price ($0.0083 per request, above C_ref $0.0075) no router sends anything to it, and even the oracle only 1–6% (6% on hard questions). Showing "hard questions go to the strong model" needs a real strong cloud model.
- **qwen3.5:9b truncation:** 66 of its 600 hard answers hit the 2,048-token limit (thinking off, asked to work step by step) and count as failures. This is fair for a deployment but lowers its scores on maths and MMLU-Pro.
- **GSM8K prompt (29 November data):** qwen3.5:9b answered GSM8K with a bare number and scored 0.16; those items are kept as collected.
- **Pre-dispatch cost estimate** (half the output cap) and simulated cloud prices and latency, as before.
- **Test size:** 291 requests, 72 hard and 50 hard-document; intervals are clustered by paper or document.
- The evaluation code is unchanged since before the data existed except for added baselines and breakdowns, which do not change any router's decisions.
