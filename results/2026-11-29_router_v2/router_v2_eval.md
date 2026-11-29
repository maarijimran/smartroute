# Router v2 evaluation

Test split: 169 requests (76 papers or items), never used for fitting. Reward = 0.5·quality + 0.3·cost term + 0.2·latency term. The cheap and strong tiers are local models with simulated cloud prices and latency. Differences are paired (same requests) with 95% intervals clustered by paper; * marks an interval that excludes 0.

## E1: training lineup

Lineup: local = ollama:gpt-oss:20b, cheap = ollama:qwen3.5:9b, strong = ollama:phi4:14b

| Policy | Quality | Cost $/req | Saving vs strong | Local share | Reward | Regret | Δ reward vs retrained baseline | Δ quality |
|---|---|---|---|---|---|---|---|---|
| only local (ollama:gpt-oss:20b) | 0.678 | 0.00000 | 100% | 100% | 0.746 | 0.090 |  |  |
| only cheap (ollama:qwen3.5:9b) | 0.628 | 0.00020 | 98% | 0% | 0.770 | 0.066 |  |  |
| only strong (ollama:phi4:14b) | 0.662 | 0.00822 | 0% | 0% | 0.525 | 0.311 |  |  |
| oracle (upper bound) | 0.771 | 0.00030 | 96% | 19% | 0.836 | 0.000 |  |  |
| rules | 0.618 | 0.00176 | 79% | 0% | 0.747 | 0.089 |  |  |
| baseline: frozen v3 weights from the server | 0.681 | 0.00018 | 98% | 24% | 0.788 | 0.048 |  |  |
| baseline: per-tier ridge retrained on this data | 0.703 | 0.00018 | 98% | 28% | 0.799 | 0.037 |  |  |
| router v2, quality floor 0.00 | 0.699 | 0.00015 | 98% | 34% | 0.792 | 0.044 | -0.008 [-0.013, -0.003] * | -0.004 [-0.011, +0.001] |
| router v2, quality floor 0.50 | 0.699 | 0.00015 | 98% | 34% | 0.792 | 0.044 | -0.008 [-0.013, -0.003] * | -0.004 [-0.011, +0.001] |
| router v2, floor chosen on validation | 0.699 | 0.00015 | 98% | 34% | 0.792 | 0.044 | -0.008 [-0.013, -0.003] * | -0.004 [-0.011, +0.001] |

## E2: local tier gets ollama:llama3.2:3b (replacing ollama:gpt-oss:20b)

The router never saw ollama:llama3.2:3b. Calibration bank: 79 questions.

| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |
|---|---|---|---|---|---|---|
| oracle (upper bound) | 0.766 | 0.00038 | 0.834 | 0.000 |  |  |
| only local | 0.564 | 0.00000 | 0.726 | 0.108 |  |  |
| only cheap | 0.628 | 0.00020 | 0.770 | 0.064 |  |  |
| only strong | 0.662 | 0.00822 | 0.525 | 0.308 |  |  |
| baseline: inherited per-tier weights (old lineup) | 0.617 | 0.00010 | 0.761 | 0.073 |  |  |
| baseline: full retrain on the new model | 0.683 | 0.00018 | 0.793 | 0.041 | +0.032 [-0.001, +0.061] | +0.067 [+0.024, +0.111] * |
| v2: old model's card | 0.621 | 0.00012 | 0.756 | 0.077 | -0.004 [-0.032, +0.016] | +0.004 [-0.022, +0.028] |
| v2: cold start (prior) | 0.632 | 0.00016 | 0.760 | 0.073 | -0.000 [-0.030, +0.023] | +0.015 [-0.016, +0.046] |
| v2: calibrated, 20 questions | 0.625 | 0.00012 | 0.758 | 0.075 | -0.002 [-0.031, +0.021] | +0.008 [-0.021, +0.040] |
| v2: calibrated, 40 questions | 0.655 | 0.00021 | 0.776 | 0.058 | +0.015 [-0.015, +0.040] | +0.038 [+0.007, +0.072] * |
| v2: calibrated, 60 questions | 0.675 | 0.00042 | 0.778 | 0.056 | +0.017 [-0.013, +0.044] | +0.058 [+0.024, +0.095] * |
| v2: full refit | 0.675 | 0.00041 | 0.779 | 0.055 | +0.018 [-0.013, +0.044] | +0.058 [+0.024, +0.095] * |

## E2: cheap tier gets ollama:llama3.2:3b (replacing ollama:qwen3.5:9b)

The router never saw ollama:llama3.2:3b. Calibration bank: 79 questions.

| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |
|---|---|---|---|---|---|---|
| oracle (upper bound) | 0.746 | 0.00015 | 0.822 | 0.000 |  |  |
| only local | 0.678 | 0.00000 | 0.746 | 0.076 |  |  |
| only cheap | 0.564 | 0.00019 | 0.748 | 0.074 |  |  |
| only strong | 0.662 | 0.00822 | 0.525 | 0.297 |  |  |
| baseline: inherited per-tier weights (old lineup) | 0.611 | 0.00016 | 0.765 | 0.058 |  |  |
| baseline: full retrain on the new model | 0.643 | 0.00007 | 0.755 | 0.067 | -0.009 [-0.030, +0.013] | +0.032 [-0.008, +0.071] |
| v2: old model's card | 0.623 | 0.00013 | 0.762 | 0.060 | -0.003 [-0.016, +0.010] | +0.012 [-0.012, +0.034] |
| v2: cold start (prior) | 0.602 | 0.00015 | 0.762 | 0.061 | -0.003 [-0.021, +0.014] | -0.009 [-0.046, +0.023] |
| v2: calibrated, 20 questions | 0.574 | 0.00017 | 0.749 | 0.074 | -0.016 [-0.040, +0.004] | -0.037 [-0.086, +0.004] |
| v2: calibrated, 40 questions | 0.592 | 0.00032 | 0.727 | 0.096 | -0.038 [-0.064, -0.013] * | -0.019 [-0.074, +0.030] |
| v2: calibrated, 60 questions | 0.695 | 0.00029 | 0.748 | 0.075 | -0.017 [-0.047, +0.014] | +0.084 [+0.027, +0.137] * |
| v2: full refit | 0.657 | 0.00023 | 0.748 | 0.074 | -0.016 [-0.035, +0.003] | +0.046 [+0.010, +0.083] * |

## E2: strong tier gets ollama:llama3.2:3b (replacing ollama:phi4:14b)

The router never saw ollama:llama3.2:3b. Calibration bank: 79 questions.

| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |
|---|---|---|---|---|---|---|
| oracle (upper bound) | 0.772 | 0.00023 | 0.838 | 0.000 |  |  |
| only local | 0.678 | 0.00000 | 0.746 | 0.092 |  |  |
| only cheap | 0.628 | 0.00020 | 0.770 | 0.068 |  |  |
| only strong | 0.564 | 0.00771 | 0.493 | 0.345 |  |  |
| baseline: inherited per-tier weights (old lineup) | 0.703 | 0.00018 | 0.799 | 0.039 |  |  |
| baseline: full retrain on the new model | 0.703 | 0.00018 | 0.799 | 0.039 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| v2: old model's card | 0.700 | 0.00014 | 0.789 | 0.049 | -0.010 [-0.016, -0.004] * | -0.004 [-0.011, +0.004] |
| v2: cold start (prior) | 0.700 | 0.00014 | 0.789 | 0.049 | -0.010 [-0.016, -0.004] * | -0.004 [-0.011, +0.004] |
| v2: calibrated, 20 questions | 0.700 | 0.00014 | 0.789 | 0.049 | -0.010 [-0.016, -0.004] * | -0.004 [-0.011, +0.004] |
| v2: calibrated, 40 questions | 0.700 | 0.00014 | 0.789 | 0.049 | -0.010 [-0.016, -0.004] * | -0.004 [-0.011, +0.004] |
| v2: calibrated, 60 questions | 0.700 | 0.00014 | 0.789 | 0.049 | -0.010 [-0.016, -0.004] * | -0.004 [-0.011, +0.004] |
| v2: full refit | 0.700 | 0.00014 | 0.789 | 0.049 | -0.010 [-0.016, -0.004] * | -0.004 [-0.011, +0.004] |

## E3: calibration curve

Test Brier score of a never-seen model's card (lower is better) after n calibration questions.

**ollama:gpt-oss:20b**: prior 0.1367, full refit 0.1216 (bank 79)

| n | informative | random |
|---|---|---|
| 5 | 0.1218 | 0.1384 |
| 10 | 0.1246 | 0.1283 |
| 20 | 0.1226 | 0.1279 |
| 40 | 0.1196 | 0.1292 |
| 60 | 0.1231 | 0.1301 |

**ollama:llama3.2:3b**: prior 0.1658, full refit 0.1556 (bank 79)

| n | informative | random |
|---|---|---|
| 5 | 0.1609 | 0.1620 |
| 10 | 0.1615 | 0.1613 |
| 20 | 0.1693 | 0.1600 |
| 40 | 0.1605 | 0.1587 |
| 60 | 0.1572 | 0.1617 |

**ollama:phi4:14b**: prior 0.1427, full refit 0.1345 (bank 79)

| n | informative | random |
|---|---|---|
| 5 | 0.1381 | 0.1446 |
| 10 | 0.1359 | 0.1434 |
| 20 | 0.1372 | 0.1445 |
| 40 | 0.1363 | 0.1452 |
| 60 | 0.1389 | 0.1477 |

**ollama:qwen3.5:9b**: prior 0.1789, full refit 0.1839 (bank 79)

| n | informative | random |
|---|---|---|
| 5 | 0.1868 | 0.1849 |
| 10 | 0.1822 | 0.1879 |
| 20 | 0.1811 | 0.1977 |
| 40 | 0.1795 | 0.1976 |
| 60 | 0.1852 | 0.1981 |

