# blind-spots

**Do AI threat modellers see the same things, and miss the same things?** This repository holds the
code and data for a study of evidence-sensitivity, noise and shared blind spots in LLM threat
modelling of an SL5-style AI facility. It is a project for the Apart Research × SL5 sprint (Track 2,
Threat Modelling) and its later conference versions. The full plan is in
`../Project_Apart_Shared_Blind_Spots.md`.

> **Private repository.** Do not publish the repo, a preprint or an anonymised copy until the
> sprint's infohazard review has cleared (§5, §15.5 of the plan).
>
> **Pre-existing code: none.** All code was written for this project.

## Setup (everything stays inside the project folder)

```bash
# from "APART_Threat Intelligence/" (the parent folder)
python -m venv .venv
.venv/Scripts/python.exe -m pip install --no-cache-dir -e "blind-spots[test]"
```

- **API key.** The OpenRouter key is read from `../.env` (`OpenRouter_API_KEY=...`) or from the
  environment variable `OPENROUTER_API_KEY`. `.env` is git-ignored.
- **Matplotlib cache.** It is written to `blind-spots/.mplconfig`, which is also git-ignored.

## Layout

```
config/models.yaml            observer + matcher models, sampling params, spend guard
specs/sl5_facility/           base_spec.md, base_spec_paraphrase.md, controls.yaml (30 controls), variants/
prereg/PREREGISTRATION.md     H1–H4, metrics, tests; frozen hashes appended by freeze_prereg.py
src/blindspots/
  llm.py        OpenRouter client: disk cache, retries, cost log, spending guard        (A5)
  specs.py      build X1/X2/Y1/Y2 + diff-check                                         (A3–A4)
  observers.py  single-prompt + STRIDE runs, JSON validation, checkpointed grid        (A6, A12)
  matcher.py    blind two-model matcher, blinded disagreement queue                    (A7, A13)
  capture.py    capture table (run x control x detected)                               (A13)
  audit.py      stratified 60-decision audit, κ, inter-annotator κ                     (A14, A21)
  sdt.py        H, F, Δ, d′, c; H1 permutation tests                                   (A8, A15)
  noise.py      seed / wording / control noise budget; H2 run-level permutation        (A8, A16)
  dependence.py tier-adjusted φ, family excess (H3), union coverage, K_cov             (A8, A17)
  estimators.py Chapman, Chao, log-linear (indep / family-aware / AIC), cluster bootstrap (A8, A18)
  simulate.py   synthetic data with known answers                                      (A9, A27)
  analysis.py   RQ1→RQ4 orchestration, Holm, baselines, summary.md
  plots.py      Figures 1–4
scripts/                      command-line entry points (see docs/RUNBOOK.md)
  monitoring/                 helpers used while the grid ran (run quality check, log watcher, retry loop)
tests/                        unit tests (no API calls): python -m pytest -q
runs/                         raw/ and matched/ model outputs, capture tables (API cache + cost log git-ignored)
  all_models/sl5_facility/    the 20-model data set: capture_{error,intersection,union}.csv
audit/                        hand-labelling queues, audit sheets and the AI review (audit/sl5_facility/review/)
results/                      analysis outputs and figures
  all_models/                 20-model analyses per label rule (error = final, author, intersection, union)
  all_models/forecast/        blind-spot forecast analyses (exploratory)
  sl5_facility/               six original models, five runs per variant
  report_assets/              numbers, LaTeX tables and figures written by build_report_assets.py
report/                       the sprint report: main.tex, references.bib, figures/ (Overleaf-ready)
paper/ijcai27/                IJCAI-27 skeleton + refs.bib
docs/                         RUNBOOK.md (steps), RUN_ORDER_AFTER_LABELLING.md, SMOKE_TEST.md, stage3_designs.md
```

## The report

`report/` holds only `main.tex`, `references.bib` and `figures/`. Upload the folder to Overleaf and set
`main.tex` as the main file (pdfLaTeX; Overleaf runs BibTeX itself). To compile locally into `build/report/`
(git-ignored) and check the sprint limits (abstract 150–250 words, main text within 8 pages):

```bash
bash scripts/compile_report.sh
$PY scripts/check_report.py
```

The numbers and tables in `main.tex` are plain text, filled in from the analysis outputs on 5 December 2026.
`bash scripts/rebuild_report.sh` re-runs every analysis from the label sheets (no API calls) and rewrites
`results/`, but not the text of `main.tex`: compare the new outputs with the report by hand after a re-run.

## Quick start

```bash
cd blind-spots
PY=../.venv/Scripts/python.exe
$PY scripts/check_models.py                      # model IDs, prices, parameters, credit
$PY scripts/build_specs.py                       # validate + build variants + diff-check
$PY scripts/simulation_checks.py                 # A9: analysis code against known answers
$PY scripts/pilot.py --tag pass1                 # A10: pilot, detection by tier vs 80/50/20
$PY scripts/freeze_prereg.py                     # A11, then git commit (hash = timestamp)
$PY scripts/run_grid.py --runs 1-5 --max-spend 12            # A12: 120 runs
$PY scripts/run_grid.py --prompt stride --variants X1 Y1 --runs 1 --max-spend 2
$PY scripts/match_reports.py --max-spend 2       # A13 + hand-labelling queue
$PY scripts/build_capture.py                     # after hand labels are filled
$PY scripts/audit.py sample && $PY scripts/audit.py score    # A14
$PY scripts/analyze.py                           # A15–A18: results/sl5_facility/
$PY scripts/build_all_models.py capture --policy error       # 20-model capture table
$PY scripts/analyze_all_models.py --policy error --max-run 2 # 20-model analyses: results/all_models/error/
$PY scripts/blindspot_forecast.py                # exploratory forecast analyses: results/all_models/forecast/
$PY scripts/forecast_holdout.py                  # forecast checked on runs it did not use: .../forecast/holdout.json
$PY scripts/run_prospective.py evaluate          # prospective test (forecast frozen in prereg/PROSPECTIVE_forecast.json
                                                 # before runs/prospective/ was run): .../forecast/prospective.json
$PY scripts/family_size_analysis.py              # developers, size classes, weights: results/all_models/family_size/
$PY scripts/build_report_assets.py               # numbers, tables, figures: results/report_assets/
```

See `docs/RUNBOOK.md` for the full sprint and conference workflow, and `docs/SMOKE_TEST.md` for
the feasibility run of 4 Dec 2026.
