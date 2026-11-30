# Router v2 evaluation

Test split: 291 requests (170 papers or items), never used for fitting. Reward = 0.5·quality + 0.3·cost term + 0.2·latency term. The cheap and strong tiers are local models with simulated cloud prices and latency. Differences are paired (same requests) with 95% intervals clustered by paper; * marks an interval that excludes 0.

## E1: training lineup

Lineup: local = ollama:gpt-oss:20b, cheap = ollama:qwen3.5:9b, strong = ollama:phi4:14b

| Policy | Quality | Cost $/req | Saving vs strong | Local share | Reward | Regret | Δ reward vs retrained baseline | Δ quality |
|---|---|---|---|---|---|---|---|---|
| only local (ollama:gpt-oss:20b) | 0.689 | 0.00000 | 100% | 100% | 0.741 | 0.086 |  |  |
| only cheap (ollama:qwen3.5:9b) | 0.633 | 0.00028 | 97% | 0% | 0.672 | 0.156 |  |  |
| only strong (ollama:phi4:14b) | 0.687 | 0.00829 | 0% | 0% | 0.511 | 0.317 |  |  |
| oracle (upper bound) | 0.791 | 0.00053 | 94% | 24% | 0.828 | 0.000 |  |  |
| rules | 0.631 | 0.00122 | 85% | 0% | 0.660 | 0.168 |  |  |
| baseline: frozen v3 weights from the server | 0.671 | 0.00026 | 97% | 16% | 0.689 | 0.139 |  |  |
| baseline: per-tier ridge retrained on this data | 0.705 | 0.00015 | 98% | 44% | 0.759 | 0.069 |  |  |
| router v2, quality floor 0.00 | 0.706 | 0.00019 | 98% | 37% | 0.729 | 0.098 | -0.029 [-0.058, -0.005] * | +0.001 [-0.016, +0.017] |
| router v2, quality floor 0.50 | 0.706 | 0.00019 | 98% | 37% | 0.729 | 0.098 | -0.029 [-0.058, -0.005] * | +0.001 [-0.016, +0.017] |
| router v2, floor chosen on validation | 0.706 | 0.00019 | 98% | 37% | 0.729 | 0.098 | -0.029 [-0.058, -0.005] * | +0.001 [-0.016, +0.017] |

### E1 by question type (quality; share sent to the strong tier)

| Policy | documents (n=117) | hard documents (n=50) | general (n=52) | hard (n=72) |
|---|---|---|---|---|
| only local (ollama:gpt-oss:20b) | 0.605 (0%) | 0.560 (0%) | 0.844 (0%) | 0.806 (0%) |
| only cheap (ollama:qwen3.5:9b) | 0.634 (0%) | 0.580 (0%) | 0.615 (0%) | 0.681 (0%) |
| only strong (ollama:phi4:14b) | 0.604 (100%) | 0.600 (100%) | 0.793 (100%) | 0.806 (100%) |
| oracle (upper bound) | 0.694 (1%) | 0.720 (2%) | 0.942 (4%) | 0.889 (6%) |
| rules | 0.620 (8%) | 0.600 (2%) | 0.615 (0%) | 0.681 (0%) |
| baseline: frozen v3 weights from the server | 0.635 (0%) | 0.580 (0%) | 0.786 (0%) | 0.708 (0%) |
| baseline: per-tier ridge retrained on this data | 0.638 (0%) | 0.580 (0%) | 0.858 (0%) | 0.792 (0%) |
| router v2, quality floor 0.00 | 0.631 (0%) | 0.600 (0%) | 0.839 (0%) | 0.806 (0%) |
| router v2, quality floor 0.50 | 0.631 (0%) | 0.600 (0%) | 0.839 (0%) | 0.806 (0%) |
| router v2, floor chosen on validation | 0.631 (0%) | 0.600 (0%) | 0.839 (0%) | 0.806 (0%) |

## E2: local tier gets ollama:llama3.2:3b (replacing ollama:gpt-oss:20b)

The router never saw ollama:llama3.2:3b. Calibration bank: 165 questions.

| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |
|---|---|---|---|---|---|---|
| oracle (upper bound) | 0.775 | 0.00097 | 0.814 | 0.000 |  |  |
| only local | 0.489 | 0.00000 | 0.668 | 0.146 |  |  |
| only cheap | 0.633 | 0.00028 | 0.672 | 0.142 |  |  |
| only strong | 0.687 | 0.00829 | 0.511 | 0.303 |  |  |
| baseline: inherited per-tier weights (old lineup) | 0.561 | 0.00012 | 0.685 | 0.129 |  |  |
| baseline: full retrain on the new model | 0.668 | 0.00027 | 0.687 | 0.127 | +0.002 [-0.041, +0.039] | +0.107 [+0.066, +0.147] * |
| v2: old model's card | 0.561 | 0.00017 | 0.679 | 0.135 | -0.007 [-0.022, +0.005] | +0.000 [-0.015, +0.014] |
| v2: cold start (prior) | 0.570 | 0.00020 | 0.674 | 0.140 | -0.011 [-0.032, +0.008] | +0.009 [-0.009, +0.028] |
| v2: calibrated, 20 questions | 0.584 | 0.00022 | 0.682 | 0.132 | -0.003 [-0.024, +0.016] | +0.023 [+0.005, +0.042] * |
| v2: calibrated, 40 questions | 0.605 | 0.00026 | 0.688 | 0.126 | +0.003 [-0.023, +0.026] | +0.043 [+0.020, +0.069] * |
| v2: calibrated, 60 questions | 0.659 | 0.00042 | 0.686 | 0.128 | +0.001 [-0.040, +0.037] | +0.098 [+0.056, +0.141] * |
| v2: full refit | 0.659 | 0.00042 | 0.686 | 0.128 | +0.001 [-0.040, +0.037] | +0.098 [+0.056, +0.141] * |

## E2: cheap tier gets ollama:llama3.2:3b (replacing ollama:qwen3.5:9b)

The router never saw ollama:llama3.2:3b. Calibration bank: 165 questions.

| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |
|---|---|---|---|---|---|---|
| oracle (upper bound) | 0.767 | 0.00059 | 0.811 | 0.000 |  |  |
| only local | 0.689 | 0.00000 | 0.741 | 0.070 |  |  |
| only cheap | 0.489 | 0.00019 | 0.692 | 0.119 |  |  |
| only strong | 0.687 | 0.00829 | 0.511 | 0.300 |  |  |
| baseline: inherited per-tier weights (old lineup) | 0.609 | 0.00013 | 0.743 | 0.068 |  |  |
| baseline: full retrain on the new model | 0.681 | 0.00005 | 0.756 | 0.055 | +0.013 [-0.001, +0.028] | +0.072 [+0.041, +0.103] * |
| v2: old model's card | 0.583 | 0.00018 | 0.726 | 0.085 | -0.017 [-0.035, -0.001] * | -0.026 [-0.056, -0.001] * |
| v2: cold start (prior) | 0.510 | 0.00023 | 0.699 | 0.112 | -0.044 [-0.074, -0.019] * | -0.099 [-0.144, -0.061] * |
| v2: calibrated, 20 questions | 0.525 | 0.00036 | 0.691 | 0.120 | -0.052 [-0.084, -0.025] * | -0.084 [-0.141, -0.036] * |
| v2: calibrated, 40 questions | 0.506 | 0.00030 | 0.689 | 0.122 | -0.054 [-0.084, -0.029] * | -0.103 [-0.152, -0.062] * |
| v2: calibrated, 60 questions | 0.656 | 0.00026 | 0.734 | 0.077 | -0.009 [-0.024, +0.006] | +0.047 [+0.017, +0.078] * |
| v2: full refit | 0.680 | 0.00024 | 0.737 | 0.074 | -0.006 [-0.023, +0.011] | +0.070 [+0.033, +0.106] * |

## E2: strong tier gets ollama:llama3.2:3b (replacing ollama:phi4:14b)

The router never saw ollama:llama3.2:3b. Calibration bank: 165 questions.

| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |
|---|---|---|---|---|---|---|
| oracle (upper bound) | 0.775 | 0.00019 | 0.825 | 0.000 |  |  |
| only local | 0.689 | 0.00000 | 0.741 | 0.084 |  |  |
| only cheap | 0.633 | 0.00028 | 0.672 | 0.153 |  |  |
| only strong | 0.489 | 0.00757 | 0.431 | 0.394 |  |  |
| baseline: inherited per-tier weights (old lineup) | 0.705 | 0.00015 | 0.759 | 0.066 |  |  |
| baseline: full retrain on the new model | 0.705 | 0.00015 | 0.759 | 0.066 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| v2: old model's card | 0.708 | 0.00022 | 0.737 | 0.088 | -0.022 [-0.047, -0.000] * | +0.003 [-0.014, +0.020] |
| v2: cold start (prior) | 0.710 | 0.00018 | 0.739 | 0.086 | -0.019 [-0.044, +0.002] | +0.004 [-0.011, +0.020] |
| v2: calibrated, 20 questions | 0.710 | 0.00018 | 0.739 | 0.086 | -0.019 [-0.044, +0.002] | +0.004 [-0.011, +0.020] |
| v2: calibrated, 40 questions | 0.710 | 0.00018 | 0.739 | 0.086 | -0.019 [-0.044, +0.002] | +0.004 [-0.011, +0.020] |
| v2: calibrated, 60 questions | 0.710 | 0.00018 | 0.739 | 0.086 | -0.019 [-0.044, +0.002] | +0.004 [-0.011, +0.020] |
| v2: full refit | 0.710 | 0.00018 | 0.739 | 0.086 | -0.019 [-0.044, +0.002] | +0.004 [-0.011, +0.020] |

## E3: calibration curve

Test Brier score of a never-seen model's card (lower is better) after n calibration questions.

**ollama:gpt-oss:20b**: prior 0.1628, full refit 0.1519 (bank 165)

| n | informative | random |
|---|---|---|
| 5 | 0.1522 | 0.1664 |
| 10 | 0.1577 | 0.1739 |
| 20 | 0.1587 | 0.1671 |
| 40 | 0.1580 | 0.1535 |
| 60 | 0.1538 | 0.1548 |
| 100 | 0.1567 | 0.1555 |

**ollama:llama3.2:3b**: prior 0.2346, full refit 0.1976 (bank 165)

| n | informative | random |
|---|---|---|
| 5 | 0.2410 | 0.2222 |
| 10 | 0.2252 | 0.2064 |
| 20 | 0.2240 | 0.2048 |
| 40 | 0.2215 | 0.2018 |
| 60 | 0.2019 | 0.2004 |
| 100 | 0.1971 | 0.1982 |

**ollama:phi4:14b**: prior 0.1634, full refit 0.1534 (bank 165)

| n | informative | random |
|---|---|---|
| 5 | 0.1532 | 0.1692 |
| 10 | 0.1574 | 0.1625 |
| 20 | 0.1604 | 0.1679 |
| 40 | 0.1568 | 0.1574 |
| 60 | 0.1539 | 0.1573 |
| 100 | 0.1626 | 0.1602 |

**ollama:qwen3.5:9b**: prior 0.1933, full refit 0.1979 (bank 165)

| n | informative | random |
|---|---|---|
| 5 | 0.1953 | 0.1997 |
| 10 | 0.1943 | 0.2004 |
| 20 | 0.1955 | 0.1993 |
| 40 | 0.1964 | 0.1989 |
| 60 | 0.1972 | 0.1972 |
| 100 | 0.2021 | 0.1982 |

