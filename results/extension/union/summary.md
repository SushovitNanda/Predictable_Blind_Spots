# Exploratory extension (policy: union)

19 models, 11 developers, 215 runs.

## E1 per model (pooled over tiers)

| set       | family    | size     | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |
|:----------|:----------|:---------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|
| extension | anthropic | flagship | anthropic/claude-opus-5.5              | 0.983 | 0.483 |   0.5   |      0.333 |      0.65  |     2.008 | -0.963 |
| extension | baidu     | small    | baidu/ernie-5.5-flash-preview:free     | 0.95  | 0.383 |   0.567 |      0.433 |      0.692 |     1.904 | -0.658 |
| extension | cohere    | large    | cohere/command-a-plus                  | 0.433 | 0.233 |   0.2   |      0.067 |      0.317 |     0.554 |  0.444 |
| extension | minimax   | large    | minimax/minimax-m4                     | 0.908 | 0.492 |   0.417 |      0.258 |      0.567 |     1.331 | -0.645 |
| extension | mistral   | large    | mistralai/mistral-large-4-0            | 0.914 | 0.514 |   0.4   |      0.272 |      0.536 |     1.308 | -0.689 |
| extension | mistral   | small    | mistralai/mistral-small-2603           | 0.533 | 0.267 |   0.267 |      0.125 |      0.408 |     0.7   |  0.267 |
| extension | moonshot  | large    | moonshotai/kimi-k3.1-pro               | 0.9   | 0.3   |   0.6   |      0.483 |      0.725 |     1.783 | -0.372 |
| extension | nvidia    | large    | nvidia/nemotron-3-ultra-550b-a55b:free | 0.792 | 0.367 |   0.425 |      0.283 |      0.55  |     1.142 | -0.233 |
| extension | nvidia    | small    | nvidia/nemotron-3.5-lightning:free     | 0.392 | 0.225 |   0.167 |      0.033 |      0.3   |     0.475 |  0.51  |
| extension | openai    | flagship | openai/gpt-6.2-astra                   | 0.883 | 0.067 |   0.817 |      0.7   |      0.933 |     2.609 |  0.144 |
| extension | xai       | large    | x-ai/grok-4.7                          | 0.917 | 0.575 |   0.342 |      0.208 |      0.483 |     1.173 | -0.774 |
| extension | zai       | large    | z-ai/glm-5.4                           | 0.9   | 0.333 |   0.567 |      0.425 |      0.7   |     1.69  | -0.418 |
| extension | zai       | small    | z-ai/glm-5.3-flash                     | 0.875 | 0.417 |   0.458 |      0.325 |      0.583 |     1.344 | -0.463 |
| frozen    | anthropic | large    | anthropic/claude-sonnet-5.5            | 0.967 | 0.37  |   0.597 |      0.49  |      0.703 |     2.144 | -0.741 |
| frozen    | anthropic | small    | anthropic/claude-haiku-5.5             | 0.91  | 0.487 |   0.423 |      0.293 |      0.543 |     1.366 | -0.65  |
| frozen    | google    | large    | google/gemini-4-hydrogen               | 0.907 | 0.313 |   0.593 |      0.48  |      0.713 |     1.797 | -0.414 |
| frozen    | google    | small    | google/gemini-3.8-flash                | 0.77  | 0.113 |   0.657 |      0.54  |      0.763 |     1.938 |  0.233 |
| frozen    | openai    | large    | openai/gpt-6.2-sol                     | 0.873 | 0.253 |   0.62  |      0.51  |      0.72  |     1.798 | -0.237 |
| frozen    | openai    | small    | openai/gpt-6-luna                      | 0.77  | 0.217 |   0.553 |      0.39  |      0.697 |     1.516 |  0.022 |

## E1 by size tier

| size     | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:---------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship | easy   | 1     | 0.175 |   0.825 |     3.155 | -0.673 |          40 |         40 |      0.65  |      0.95  |
| flagship | hard   | 0.925 | 0.425 |   0.5   |     1.554 | -0.593 |          40 |         40 |      0.325 |      0.676 |
| flagship | medium | 0.875 | 0.225 |   0.65  |     1.84  | -0.187 |          40 |         40 |      0.399 |      0.85  |
| large    | easy   | 0.962 | 0.275 |   0.687 |     2.359 | -0.582 |         575 |        575 |      0.599 |      0.771 |
| large    | hard   | 0.823 | 0.504 |   0.318 |     0.912 | -0.467 |         575 |        575 |      0.159 |      0.495 |
| large    | medium | 0.828 | 0.283 |   0.544 |     1.515 | -0.186 |         575 |        575 |      0.37  |      0.687 |
| small    | easy   | 0.922 | 0.228 |   0.693 |     2.153 | -0.334 |         460 |        460 |      0.598 |      0.785 |
| small    | hard   | 0.689 | 0.385 |   0.304 |     0.785 | -0.1   |         460 |        460 |      0.157 |      0.441 |
| small    | medium | 0.704 | 0.257 |   0.448 |     1.188 |  0.058 |         460 |        460 |      0.157 |      0.678 |

## E2 dependence (tier-adjusted phi)

- all_models: same model 0.599, same developer 0.430, different developer 0.309; family excess 0.121 [0.037, 0.194]
- frozen_six: same model 0.639, same developer 0.475, different developer 0.468; family excess 0.007 [-0.049, 0.081]

## E3 output volume

Spearman(threats per run, H) = 0.56 (p 0.012); Spearman(threats per run, F) = 0.57 (p 0.010)

## E4 union coverage, 2 runs

|   k | combo_class   | tier   |   coverage |    lo |    hi |
|----:|:--------------|:-------|-----------:|------:|------:|
|   2 | same_model    | easy   |      0.988 | 0.981 | 0.994 |
|   2 | same_model    | medium |      0.842 | 0.666 | 0.977 |
|   2 | same_model    | hard   |      0.859 | 0.774 | 0.923 |
|   2 | same_model    | all    |      0.896 | 0.831 | 0.951 |
|   2 | same_family   | easy   |      0.997 | 0.993 | 1     |
|   2 | same_family   | medium |      0.88  | 0.721 | 0.994 |
|   2 | same_family   | hard   |      0.922 | 0.828 | 0.986 |
|   2 | same_family   | all    |      0.933 | 0.872 | 0.985 |
|   2 | diff_family   | easy   |      0.996 | 0.994 | 0.999 |
|   2 | diff_family   | medium |      0.882 | 0.737 | 0.991 |
|   2 | diff_family   | hard   |      0.925 | 0.864 | 0.966 |
|   2 | diff_family   | all    |      0.934 | 0.882 | 0.977 |