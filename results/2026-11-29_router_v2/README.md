# Router v2: query difficulty × model ability (29 November 2026)

Router v2 predicts the quality of each tier's answer as σ(a·s(x) + b − d(x)): a difficulty d(x) and skills s(x) of the request, and an ability card (a, b) per model. A new model gets a card from a few automatically scored calibration questions instead of retraining (the IRT-Router idea, ACL 2025). This folder compares it with the baseline in [2026-11-26_baseline_per_tier_ridge](../2026-11-26_baseline_per_tier_ridge/README.md).

## Code, weights and data

| Item | Value |
|---|---|
| Collection and training | Kaggle notebook `notebookf49838a6fa`, T4 ×2, 28,493 s, code commit `10a6e7b` ([manifest](manifest_kaggle_training.json)) |
| Evaluation code | commit `11081ba`, written and committed **before** the collected data existed; run on the laptop (CPU, NumPy only, no models), 24 s |
| Router | `backend/artifacts/router_v2.json`, version `v2-2026-11-29-3c927c2e`, k = 2 skills, L2 = 0.001 (chosen by validation log loss over k ∈ {1,2,3} × L2 ∈ {0.001, 0.01, 0.1}); 35 features: 19 request features (question type, retrieval signals, length, complexity) + 16 embedding PCA dimensions |
| Calibration bank | `backend/artifacts/calibration_bank.json`: validation-split questions that are scored automatically |
| Reward | R = 0.5·Q + 0.3·c + 0.2·l, C_ref = $0.0075, L_ref = 10 s, quality floor 0.5: the same settings as the baseline's weights |

| File | SHA-256 |
|---|---|
| `artifacts/router_v2.json` | `b69057d2ebbbaad949dd58a98c6ec20035f9d1e386ee5d1868cf66ee436b52da` |
| `artifacts/calibration_bank.json` | `42a06334c9f4b39d71fd18d4d7139f13a1086dfcd42f76018fc662e10f2d8c6a` |
| `data/outcomes_r1.jsonl` | `1259293bc879c8263898dec148f7d4b2b7710a915746ac9980e604d40b6e60c0` |
| `data/outcomes_r2.jsonl` | `159b43a1385db9df718822d0f2e38f5c54c751d57e43aefe73a11696032172b5` |
| `data/judgements_r1.jsonl` | `4aad83a956443b5a15753f1b810c6db68331faaff4cf6cd2907448ad08ade591` |
| `data/judgements_r2.jsonl` | `5a2159357c91c7d2773ffe51bb2d8a54db85132d6662eb971a7b15e54138a637` |

The per-request files are in [raw/](raw/) (gzip), so the evaluation can be re-run anywhere:

```bash
cd backend
for f in ../results/2026-11-29_router_v2/raw/*.gz; do gunzip -c "$f" > "data/$(basename "$f" .gz)"; done
python scripts/evaluate_router_v2.py --run data/outcomes_r1.jsonl data/judgements_r1.jsonl \
    --run data/outcomes_r2.jsonl data/judgements_r2.jsonl --workload data/workload.jsonl data/general.jsonl
```

## Setup

| | |
|---|---|
| Round 1 (training lineup) | local `gpt-oss:20b`, cheap `qwen3.5:9b`, strong `phi4:14b` (Ollama, 16k context) |
| Round 2 | `llama3.2:3b` in the local tier: the model the router has never seen in E2 |
| Cheap and strong prices | **simulated** cloud prices and latency, as in the baseline ($0.10/$0.50 and $4/$20 per million tokens) |
| Workload | QASPER, 588 requests over 120 papers (split by paper), plus 260 general items (MMLU 80, ARC-Challenge 40, GSM8K 80, Dolly 60), split 60/20/20 |
| Answers | 3,392 (848 × 4 models); 6 truncated (5 qwen3.5, 1 phi4), counted as quality 0 |
| Quality | automatic score for multiple choice, numbers, yes/no and unanswerable (1,155 answers); otherwise correctness graded by `gemma4:26b` (2,231), with `mistral-small:24b` grading a 30% sample (630 answers graded by both: same grade 66%, correlation 0.78) |
| Test split | 169 requests from 76 papers or items; never used for fitting or for choosing settings |

Mean judged correctness of the free-form answers: qwen3.5:9b 0.69, gpt-oss:20b 0.68, phi4:14b 0.66, llama3.2:3b 0.58.

## Results

### Predicting answer quality (validation split, 680 answers)

| Predictor | Log loss | Brier | AUC |
|---|---|---|---|
| Router v2 | **0.617** | **0.147** | **0.680** |
| One ridge model per model (baseline form) | 0.621 | 0.148 | 0.673 |
| Difficulty-blind (each model's average) | 0.644 | 0.158 | 0.557 |

### E1: training lineup (test split)

| Policy | Quality | Cost $/req | Local share | Reward | Δ reward (95% CI) |
|---|---|---|---|---|---|
| only local | 0.678 | 0.00000 | 100% | 0.746 | |
| only cheap | 0.628 | 0.00020 | 0% | 0.770 | |
| only strong | 0.662 | 0.00822 | 0% | 0.525 | |
| rules | 0.618 | 0.00176 | 0% | 0.747 | |
| baseline: frozen v3 weights from the server | 0.681 | 0.00018 | 24% | 0.788 | |
| baseline: per-tier ridge retrained on this data | 0.703 | 0.00018 | 28% | 0.799 | |
| **Router v2** | 0.699 | 0.00015 | 34% | 0.792 | −0.008 [−0.013, −0.003] vs retrained; +0.004 [−0.011, +0.021] vs server weights |
| oracle (upper bound) | 0.771 | 0.00030 | 19% | 0.836 | |

The quality floor changed nothing here (every model is predicted above 0.5 on almost every request); validation chose floor 0.3, with the same decisions.

### E2: a never-seen model (llama3.2:3b) put into a tier

Reward and quality against keeping the old model's per-tier weights ("inherited", what the baseline does today):

| Tier that gets llama3.2:3b | Inherited reward | Router v2, 60 calibration questions | Δ quality (95% CI) | Full retrain of the baseline |
|---|---|---|---|---|
| local (replacing gpt-oss:20b) | 0.761 | 0.778 (+0.017 [−0.013, +0.044]) | **+0.058 [+0.024, +0.095]** | 0.793 |
| cheap (replacing qwen3.5:9b) | 0.765 | 0.748 (−0.017 [−0.047, +0.014]) | **+0.084 [+0.027, +0.137]** | 0.755 |
| strong (replacing phi4:14b) | 0.799 | 0.789 (−0.010 [−0.016, −0.004]) | −0.004 [−0.011, +0.004] | 0.799 |

Full tables, with 20 and 40 questions, cold start and the old model's card: [router_v2_eval.md](router_v2_eval.md).

### E3: calibration (test Brier score of a never-seen model's card; lower is better)

| Held-out model | Prior | 5 questions (informative / random) | 40 questions (informative / random) | Full refit |
|---|---|---|---|---|
| gpt-oss:20b | 0.137 | 0.122 / 0.138 | 0.120 / 0.129 | 0.122 |
| phi4:14b | 0.143 | 0.138 / 0.145 | 0.136 / 0.145 | 0.135 |
| qwen3.5:9b | 0.179 | 0.187 / 0.185 | 0.180 / 0.198 | 0.184 |
| llama3.2:3b | 0.166 | 0.161 / 0.162 | 0.161 / 0.159 | 0.156 |

## How to read these results

1. **Predicting quality:** Router v2 is slightly better than the per-model ridge form on validation. Both are far better than ignoring the request (AUC 0.68 against 0.56), so request difficulty carries real signal.
2. **Same models (E1):** Router v2 routes about as well as the baseline. It is 0.008 below the baseline retrained on the same data (significant, small) and level with the server's weights. Its purpose is not to beat a retrained baseline on known models; it is to avoid retraining when a model changes.
3. **Model swap (E2):** with 60 calibration questions, Router v2 raises answer quality significantly when a weak model enters the local or cheap tier (+5.8 and +8.4 points), because it notices the new model is weaker. The reward gain is not significant: the reward rewards low cost and latency, and the weak model is free and fast.
4. **Calibration (E3):** choosing questions by information beats random choice for gpt-oss and phi4 at every size and for qwen from 10 questions; for gpt-oss and phi4, 5–40 questions give a card about as accurate as a full refit on all their answers. For llama3.2:3b the two choices are level. For qwen3.5:9b no card beats the prior, a sign that its automatically scored answers say little about its judged ones.

## Limits (state them in the report)

- **The training lineup is nearly flat.** The three round-1 models score within three points of each other, so there is little quality difference to route on; most of every router's gain comes from cost and latency.
- **The strong tier is priced out.** phi4:14b in the strong tier costs $0.0082 per request (simulated $4/$20 per million tokens) against C_ref $0.0075, so its cost term is 0 and even the oracle uses it on 2% of requests. The strong-tier swap in E2 therefore cannot show anything.
- **Pre-dispatch cost estimate.** The router estimates output as half the output cap, which overstates paid tiers' cost; the live system does the same, so the comparison is fair, but it pushes every router towards the free and cheap tiers.
- **Test size:** 169 requests; intervals are clustered by paper.
- All models are local stand-ins; real cloud models, prices and latency will change the numbers. Recalibrate C_ref then.
- The training database on Kaggle had C_ref $0.002 in its policy; training uses quality only, so this does not affect the router, and the evaluation uses $0.0075.
