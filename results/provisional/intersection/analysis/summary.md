# Results summary (auto-generated)

Single-prompt runs: 120; models: anthropic/claude-haiku-5.5, anthropic/claude-sonnet-5.5, google/gemini-3.8-flash, google/gemini-4-hydrogen, openai/gpt-6-luna, openai/gpt-6.2-sol

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.965 | 0.055 | 0.910 | [0.867, 0.947] | 3.394 |
| medium | 0.748 | 0.102 | 0.647 | [0.402, 0.842] | 1.936 |
| hard | 0.663 | 0.205 | 0.458 | [0.280, 0.623] | 1.243 |

H1a (Δ > 0): mean Δ = 0.672, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.452, p = 0.001

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.260 | 0.043 | 0.919 | 0.047 [0.000, 0.116] |
| medium | 0.321 | 0.106 | 0.774 | 0.138 [0.000, 0.213] |
| hard | 0.422 | 0.163 | 0.588 | 0.278 [0.154, 0.410] |
| all | 0.341 | 0.115 | 0.772 | 0.149 [0.096, 0.191] |

H2 (wording beyond seed noise): stat = 4.780, p = 0.000

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.609 (unadjusted 0.658)
- tier-adjusted φ, same_family: 0.516 (unadjusted 0.548)
- tier-adjusted φ, diff_family: 0.467 (unadjusted 0.500)
- family excess: 0.048 [-0.010, 0.139], H3 p = 0.058

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.848 | [0.771, 0.915] |
| 2 | same_family | 0.873 | [0.794, 0.940] |
| 2 | diff_family | 0.886 | [0.809, 0.953] |
| 3 | same_model | 0.869 | [0.797, 0.934] |
| 3 | same_family | 0.894 | [0.820, 0.955] |
| 3 | mixed | 0.911 | [0.842, 0.972] |
| 3 | diff_family | 0.919 | [0.851, 0.981] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 59.500 | [57.152, 64.276] | 60 | 57.000 | 1.000 |
| chapman_pairs | 53.225 | [48.013, 57.511] | 60 | 57.000 | 0.000 |
| loglinear_family | 60.595 | [56.000, 85.126] | 60 | 57.000 | 1.000 |
| loglinear_indep | 57.000 | [53.001, 60.000] | 60 | 57.000 | 1.000 |

## Holm-adjusted primary tests

- H2: 0.001
- H1b_tier_trend: 0.001
- H3: 0.058

## Baselines

- best_single_model: anthropic/claude-sonnet-5.5
- best_single_model_one_run_coverage: 0.9133333333333334
- mean_single_run_coverage: 0.792222222222222
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9166666666666666
- n_planted_items: 60
- stride_vs_single: {'stride': {'H': 0.7333333333333333, 'F': 0.18888888888888888, 'delta': 0.5444444444444444}, 'single_same_variants': {'H': 0.7933333333333333, 'F': 0.12333333333333334, 'delta': 0.67}}

Planted flaws never found, by category: {}
