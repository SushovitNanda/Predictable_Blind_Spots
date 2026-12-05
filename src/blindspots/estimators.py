"""RQ4: completeness estimation with dependent observers (§7.4).

Input everywhere: a binary matrix Y (items x K lists). Rows that no list detected are dropped
before estimation (they are unobservable in practice); the true N is only used for evaluation.

Estimators
  chapman_pairs      mean over list pairs of (n1+1)(n2+1)/(m+1) − 1
  chao_bc            S + [(K−1)/K] f1(f1−1) / (2(f2+1))
  loglinear 'indep'  Poisson log-linear model on the 2^K − 1 observable capture histories
  loglinear 'family' + u_all Σ_{j<k} ω_jω_k + u_fam Σ_{same-family j<k} ω_jω_k
  loglinear 'aic'    forward AIC selection of pairwise ω_jω_k terms (reported as unstable)
  N̂ = S_obs + exp(u₀) for the log-linear models.

Intervals: cluster bootstrap over controls (each control contributes its planted items),
stratified by tier (and specification in Stage 2).

Proposition (§7.3): two lists with detection p1, p2 and correlation ρ give
  N̂/N → p1p2 / (p1p2 + ρ sqrt(p1(1−p1)p2(1−p2))).
"""
from __future__ import annotations

import itertools

import numpy as np


def observed(Y: np.ndarray) -> np.ndarray:
    Y = np.asarray(Y, dtype=int)
    return Y[Y.sum(1) > 0]


def chapman_pairs(Y: np.ndarray) -> dict:
    Yo = observed(Y)
    K = Yo.shape[1]
    est = {}
    for j, k in itertools.combinations(range(K), 2):
        n1, n2 = Yo[:, j].sum(), Yo[:, k].sum()
        m = (Yo[:, j] & Yo[:, k]).sum()
        est[(j, k)] = (n1 + 1) * (n2 + 1) / (m + 1) - 1
    return {"N_hat": float(np.mean(list(est.values()))) if est else np.nan, "pairs": est}


def chao_bc(Y: np.ndarray) -> float:
    Yo = observed(Y)
    K = Yo.shape[1]
    f = Yo.sum(1)
    f1, f2 = (f == 1).sum(), (f == 2).sum()
    return float(len(Yo) + (K - 1) / K * f1 * (f1 - 1) / (2 * (f2 + 1)))


def proposition_ratio(p1: float, p2: float, rho: float) -> float:
    return p1 * p2 / (p1 * p2 + rho * np.sqrt(p1 * (1 - p1) * p2 * (1 - p2)))


# ------------------------------------------------------------------ log-linear models
def histories(K: int) -> np.ndarray:
    """All 2^K − 1 non-zero capture histories."""
    return np.array([h for h in itertools.product([0, 1], repeat=K) if any(h)], dtype=float)


def history_counts(Y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    Yo = observed(Y)
    K = Yo.shape[1]
    H = histories(K)
    codes = Yo @ (2 ** np.arange(K)[::-1])
    hcodes = H @ (2 ** np.arange(K)[::-1])
    counts = np.array([(codes == c).sum() for c in hcodes], dtype=float)
    return H, counts


def design(H: np.ndarray, model: str, families: list | None = None, pair_terms: list | None = None) -> np.ndarray:
    K = H.shape[1]
    cols = [np.ones(len(H))] + [H[:, k] for k in range(K)]
    if model == "family":
        if families is None:
            raise ValueError("family model needs a family label per list")
        all_pairs = sum(H[:, j] * H[:, k] for j, k in itertools.combinations(range(K), 2))
        fam_pairs = sum(H[:, j] * H[:, k] for j, k in itertools.combinations(range(K), 2) if families[j] == families[k])
        cols += [all_pairs, fam_pairs if not np.isscalar(fam_pairs) else np.zeros(len(H))]
    if pair_terms:
        cols += [H[:, j] * H[:, k] for j, k in pair_terms]
    return np.column_stack(cols)


def poisson_fit(X: np.ndarray, y: np.ndarray, max_iter: int = 100, tol: float = 1e-9, ridge: float = 1e-8) -> dict:
    """Poisson GLM, log link, Newton–Raphson with step halving."""
    beta = np.zeros(X.shape[1])
    beta[0] = np.log(max(y.mean(), 0.5))

    def loglik(b):
        eta = np.clip(X @ b, -30, 30)
        return float(np.sum(y * eta - np.exp(eta)))
    ll = loglik(beta)
    converged = False
    for _ in range(max_iter):
        mu = np.exp(np.clip(X @ beta, -30, 30))
        grad = X.T @ (y - mu)
        hess = X.T @ (X * mu[:, None]) + ridge * np.eye(X.shape[1])
        try:
            step = np.linalg.solve(hess, grad)
        except np.linalg.LinAlgError:
            break
        t, improved = 1.0, False
        while t > 1e-6:
            nb = beta + t * step
            nll = loglik(nb)
            if nll >= ll - 1e-12:
                improved = True
                break
            t /= 2
        if not improved:
            converged = True  # no ascent direction left
            break
        beta, old = nb, ll
        ll = nll
        if abs(ll - old) < tol * (1 + abs(ll)):
            converged = True
            break
    return {"beta": beta, "loglik": ll, "converged": converged, "aic": -2 * ll + 2 * X.shape[1]}


def loglinear(Y: np.ndarray, model: str = "indep", families: list | None = None,
              max_pair_terms: int = 6) -> dict:
    Yo = observed(Y)
    S = len(Yo)
    H, y = history_counts(Y)
    if model in ("indep", "family"):
        fit = poisson_fit(design(H, model, families), y)
        terms = None
    elif model == "aic":
        K = H.shape[1]
        terms: list = []
        fit = poisson_fit(design(H, "indep"), y)
        candidates = list(itertools.combinations(range(K), 2))
        while len(terms) < max_pair_terms:
            best = None
            for c in candidates:
                if c in terms:
                    continue
                f = poisson_fit(design(H, "indep", pair_terms=terms + [c]), y)
                if best is None or f["aic"] < best[1]["aic"]:
                    best = (c, f)
            if best is None or best[1]["aic"] >= fit["aic"] - 1e-9:
                break
            terms.append(best[0])
            fit = best[1]
    else:
        raise ValueError(model)
    f0 = float(np.exp(np.clip(fit["beta"][0], -30, 30)))
    return {"N_hat": S + f0, "f0": f0, "S_obs": S, "beta": fit["beta"], "converged": fit["converged"],
            "aic": fit["aic"], "pair_terms": terms, "diverged": f0 > 50 * max(S, 1)}


# ------------------------------------------------------------------ bootstrap
ESTIMATORS = {
    "chapman_pairs": lambda Y, fam: chapman_pairs(Y)["N_hat"],
    "chao_bc": lambda Y, fam: chao_bc(Y),
    "loglinear_indep": lambda Y, fam: loglinear(Y, "indep")["N_hat"],
    "loglinear_family": lambda Y, fam: loglinear(Y, "family", fam)["N_hat"],
}
SLOW_ESTIMATORS = {"loglinear_aic": lambda Y, fam: loglinear(Y, "aic")["N_hat"]}


def cluster_bootstrap(Y: np.ndarray, clusters: np.ndarray, strata: np.ndarray, families: list,
                      estimators: dict | None = None, B: int = 500, seed: int = 0) -> dict:
    """Percentile intervals; resamples clusters (controls) within strata (tier[, spec])."""
    estimators = estimators or ESTIMATORS
    rng = np.random.default_rng(seed)
    Y = np.asarray(Y, dtype=int)
    clusters, strata = np.asarray(clusters), np.asarray(strata)
    ucl = np.unique(clusters)
    cl_stratum = {c: strata[clusters == c][0] for c in ucl}
    by_stratum: dict = {}
    for c in ucl:
        by_stratum.setdefault(cl_stratum[c], []).append(c)
    rows_of = {c: np.where(clusters == c)[0] for c in ucl}
    point = {k: f(Y, families) for k, f in estimators.items()}
    boots = {k: [] for k in estimators}
    for _ in range(B):
        idx = []
        for s, cl in by_stratum.items():
            for c in rng.choice(cl, size=len(cl), replace=True):
                idx.extend(rows_of[c])
        Yb = Y[idx]
        for k, f in estimators.items():
            try:
                boots[k].append(f(Yb, families))
            except Exception:
                boots[k].append(np.nan)
    out = {}
    for k in estimators:
        b = np.array(boots[k], dtype=float)
        b = b[np.isfinite(b)]
        lo, hi = np.percentile(b, [2.5, 97.5]) if len(b) else (np.nan, np.nan)
        out[k] = {"N_hat": point[k], "lo": lo, "hi": hi, "width": hi - lo}
    return out
