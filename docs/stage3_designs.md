# Stage 3 designs (after reviews)

Stage 3 work is chosen by what reviewers criticise (§15.3 of the plan). Two items already have
working scripts:

- **A32 adaptive querying:** `scripts/adaptive.py`, evaluated offline on existing runs. It needs
  10 or more runs per model (`run_grid.py --runs 6-10`).
- **A33 other reviewer tasks:** `scripts/estimate_generic.py` takes any item × list matrix with
  known truth.
- **A31 human baseline:** give a practitioner `specs/sl5_facility/variants/X1.md` and the threat
  JSON format. Put their answer in `runs/sl5_facility/raw/single/X1/human__practitioner/run1.json`
  in the same format, with `family: human`. The matcher and analysis then treat them as one more
  observer.

The other two items are designs only, because they depend on Stage 2 data.

## A29: planted-to-unplanted transfer

Question: are planted flaws as detectable as threats that are naturally present?

1. Take the real system from A26, whose expert list we did not write, and plant 10 controls in it
   using the same ablation protocol. Use `new_spec.py` with a reduced design, or plant into
   `system.md`.
2. Using the same runs, estimate detection rates for planted flaws (truth known) and for the expert
   list's naturally present threats (truth = the expert list).
3. If the two detection curves agree within tier, use the planted-flaw capture model to correct
   completeness estimates for unplanted threats. Use a common log-linear model with an indicator
   for planted versus natural, and test that indicator's interactions.
4. Report the ratio of natural to planted detection by RAND category, with intervals.

## A30: matching error and false threats inside the estimator

The current estimators assume matching is perfect. The audit (A14) gives each matcher's per-cell
false-positive and false-negative rates.

1. Treat the observed capture history as a misclassified version of the true history. Each cell
   flips with the audited error rates, separately for matcher-positive and matcher-negative
   decisions.
2. Fit by SIMEX (simulation-extrapolation): add extra misclassification at levels λ = 0.5, 1, 1.5
   and 2 times the audited rate, refit the family-aware log-linear model, and extrapolate N̂
   back to λ = −1.
3. Alternatively, fit a latent-class model with known misclassification. This uses EM over the
   true histories and has the same design matrix as `estimators.design`.
4. Propagate audit uncertainty by bootstrapping the audit sample jointly with the controls.
5. Validate on simulated data from `simulate.correlated_lists` with injected flip errors, and check
   coverage the same way as `scripts/simulation_study.py`.
