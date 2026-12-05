# Exploratory extension (policy: intersection)

19 models, 11 developers, 215 runs.

## E1 per model (pooled over tiers)

| set       | family    | size     | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |
|:----------|:----------|:---------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|
| extension | anthropic | flagship | anthropic/claude-opus-5.5              | 0.9   | 0.233 |   0.667 |      0.517 |      0.8   |     1.959 | -0.266 |
| extension | baidu     | small    | baidu/ernie-5.5-flash-preview:free     | 0.867 | 0.175 |   0.692 |      0.533 |      0.833 |     2.021 | -0.086 |
| extension | cohere    | large    | cohere/command-a-plus                  | 0.358 | 0.117 |   0.242 |      0.092 |      0.375 |     0.816 |  0.768 |
| extension | minimax   | large    | minimax/minimax-m4                     | 0.817 | 0.233 |   0.583 |      0.45  |      0.708 |     1.614 | -0.086 |
| extension | mistral   | large    | mistralai/mistral-large-4-0            | 0.819 | 0.2   |   0.619 |      0.476 |      0.761 |     1.732 | -0.034 |
| extension | mistral   | small    | mistralai/mistral-small-2603           | 0.433 | 0.142 |   0.292 |      0.133 |      0.433 |     0.893 |  0.613 |
| extension | moonshot  | large    | moonshotai/kimi-k3.1-pro               | 0.833 | 0.142 |   0.692 |      0.592 |      0.792 |     2.016 |  0.052 |
| extension | nvidia    | large    | nvidia/nemotron-3-ultra-550b-a55b:free | 0.733 | 0.175 |   0.558 |      0.433 |      0.675 |     1.541 |  0.154 |
| extension | nvidia    | small    | nvidia/nemotron-3.5-lightning:free     | 0.3   | 0.083 |   0.217 |      0.108 |      0.333 |     0.841 |  0.94  |
| extension | openai    | flagship | openai/gpt-6.2-astra                   | 0.8   | 0     |   0.8   |      0.667 |      0.917 |     3.224 |  0.788 |
| extension | xai       | large    | x-ai/grok-4.7                          | 0.833 | 0.275 |   0.558 |      0.425 |      0.675 |     1.549 | -0.182 |
| extension | zai       | large    | z-ai/glm-5.4                           | 0.775 | 0.2   |   0.575 |      0.467 |      0.667 |     1.581 |  0.042 |
| extension | zai       | small    | z-ai/glm-5.3-flash                     | 0.775 | 0.183 |   0.592 |      0.425 |      0.742 |     1.641 |  0.073 |
| frozen    | anthropic | large    | anthropic/claude-sonnet-5.5            | 0.913 | 0.133 |   0.78  |      0.68  |      0.873 |     2.458 | -0.124 |
| frozen    | anthropic | small    | anthropic/claude-haiku-5.5             | 0.827 | 0.19  |   0.637 |      0.517 |      0.757 |     1.811 | -0.031 |
| frozen    | google    | large    | google/gemini-4-hydrogen               | 0.893 | 0.133 |   0.76  |      0.663 |      0.853 |     2.343 | -0.066 |
| frozen    | google    | small    | google/gemini-3.8-flash                | 0.74  | 0.06  |   0.68  |      0.557 |      0.79  |     2.184 |  0.451 |
| frozen    | openai    | large    | openai/gpt-6.2-sol                     | 0.733 | 0.11  |   0.623 |      0.517 |      0.72  |     1.84  |  0.3   |
| frozen    | openai    | small    | openai/gpt-6-luna                      | 0.647 | 0.097 |   0.55  |      0.4   |      0.68  |     1.668 |  0.459 |

## E1 by size tier

| size     | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:---------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship | easy   | 0.95  | 0.05  |   0.9   |     3.093 | -0     |          40 |         40 |      0.825 |      0.975 |
| flagship | hard   | 0.875 | 0.225 |   0.65  |     1.84  | -0.187 |          40 |         40 |      0.45  |      0.825 |
| flagship | medium | 0.725 | 0.075 |   0.65  |     1.951 |  0.394 |          40 |         40 |      0.375 |      0.875 |
| large    | easy   | 0.943 | 0.083 |   0.859 |     2.948 | -0.097 |         575 |        575 |      0.819 |      0.901 |
| large    | hard   | 0.685 | 0.235 |   0.45  |     1.203 |  0.12  |         575 |        575 |      0.304 |      0.574 |
| large    | medium | 0.755 | 0.153 |   0.602 |     1.709 |  0.166 |         575 |        575 |      0.375 |      0.779 |
| small    | easy   | 0.889 | 0.054 |   0.835 |     2.813 |  0.189 |         460 |        460 |      0.787 |      0.88  |
| small    | hard   | 0.515 | 0.17  |   0.346 |     0.991 |  0.457 |         460 |        460 |      0.165 |      0.528 |
| small    | medium | 0.659 | 0.154 |   0.504 |     1.423 |  0.303 |         460 |        460 |      0.204 |      0.748 |

## E2 dependence (tier-adjusted phi)

- all_models: same model 0.591, same developer 0.458, different developer 0.368; family excess 0.090 [0.030, 0.149]
- frozen_six: same model 0.609, same developer 0.516, different developer 0.467; family excess 0.048 [-0.010, 0.139]

## E3 output volume

Spearman(threats per run, H) = 0.44 (p 0.057); Spearman(threats per run, F) = 0.49 (p 0.032)

## E4 union coverage, 2 runs

|   k | combo_class   | tier   |   coverage |    lo |    hi |
|----:|:--------------|:-------|-----------:|------:|------:|
|   2 | same_model    | easy   |      0.976 | 0.958 | 0.991 |
|   2 | same_model    | medium |      0.79  | 0.581 | 0.965 |
|   2 | same_model    | hard   |      0.74  | 0.618 | 0.837 |
|   2 | same_model    | all    |      0.835 | 0.753 | 0.903 |
|   2 | same_family   | easy   |      0.988 | 0.973 | 0.999 |
|   2 | same_family   | medium |      0.812 | 0.59  | 0.98  |
|   2 | same_family   | hard   |      0.824 | 0.697 | 0.92  |
|   2 | same_family   | all    |      0.875 | 0.791 | 0.943 |
|   2 | diff_family   | easy   |      0.993 | 0.989 | 0.996 |
|   2 | diff_family   | medium |      0.817 | 0.614 | 0.976 |
|   2 | diff_family   | hard   |      0.807 | 0.688 | 0.903 |
|   2 | diff_family   | all    |      0.872 | 0.791 | 0.935 |