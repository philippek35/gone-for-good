"""Small, dependency-light linear IV / OLS estimators used by build_data.py.

Only numpy and pandas are required. The functions reproduce the Stata
commands used in the authors' do-files for the cases we need:

* ``ivreg2 ... i.id_state, r partial(i.id_state)``  (county level)
  -> 2SLS, group fixed effects partialled out, heteroskedasticity-robust
     "HC0" covariance (ivreg2 applies no small-sample correction without
     the ``small`` option).
* ``ivreghdfe ..., absorb(pan_id) cluster(pan_id)``  (individual level)
  -> 2SLS, county fixed effects absorbed, singleton groups dropped,
     cluster-robust covariance with Stata's small-sample factor.
* ``ivreg2 ... [w=...], r partial(i.id_district)``  (ANES, analytic weights)

The weak-identification statistics are the Kleibergen-Paap rk statistics
for the special case of one endogenous regressor and one excluded
instrument, where they reduce to a robust (or cluster-robust) score test
(rk LM) and a robust Wald test on the excluded instrument in the first
stage (rk Wald F).  These closed forms reproduce the published values in
the authors' Table 2 exactly; for other cases treat them as checks.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class Fit:
    params: dict
    se: dict
    nobs: int
    n_groups: int | None
    n_clusters: int | None
    r2_partial: float | None
    kp_lm: float | None = None
    kp_wald_f: float | None = None
    first_stage_coef: float | None = None
    cov_type: str = ""
    extra: dict = field(default_factory=dict)


def _wdemean(m: np.ndarray, groups: np.ndarray, w: np.ndarray | None) -> np.ndarray:
    """Subtract (weighted) group means column by column."""
    df = pd.DataFrame(m)
    if w is None:
        return (df - df.groupby(groups).transform("mean")).to_numpy()
    ws = pd.Series(w)
    num = df.mul(ws, axis=0).groupby(groups).transform("sum")
    den = ws.groupby(groups).transform("sum")
    return (df - num.div(den, axis=0)).to_numpy()


def _resid(v: np.ndarray, W: np.ndarray) -> np.ndarray:
    if W.shape[1] == 0:
        return v
    beta, *_ = np.linalg.lstsq(W, v, rcond=None)
    return v - W @ beta


def fit_linear(
    data: pd.DataFrame,
    y: str,
    exog: list[str],
    endog: list[str] | None = None,
    instruments: list[str] | None = None,
    factors: list[str] | None = None,
    fe: str | None = None,
    weights: str | None = None,
    cov: str = "robust",
    cluster: str | None = None,
    drop_singletons: bool = False,
    keep_rows_with: list[str] | None = None,
) -> Fit:
    """OLS (no endog) or 2SLS with optional one-way fixed effects.

    cov:
      'robust'     HC0 sandwich, no small-sample correction (ivreg2 ``r``)
      'robust_dof' HC0 * N/(N-K-G): robust with a degrees-of-freedom
                   correction that counts absorbed fixed effects
      'cluster'    cluster-robust by ``cluster`` with the usual Stata small-sample
                   factor (N-1)/(N-K) * M/(M-1); this reproduces the published
                   clustered standard errors in the authors' Table 4
    """
    endog = endog or []
    instruments = instruments or []
    factors = factors or []
    cols = [y] + exog + endog + instruments + factors
    for extra in [fe, weights, cluster] + (keep_rows_with or []):
        if extra and extra not in cols:
            cols.append(extra)
    s = data[cols].dropna().copy()
    if weights:
        s = s[s[weights] > 0]  # Stata drops zero analytic weights
    if fe and drop_singletons:
        while True:
            size = s.groupby(fe)[fe].transform("size")
            if (size > 1).all():
                break
            s = s[size > 1]

    parts = [s[exog].to_numpy(float)] if exog else []
    names = list(exog)
    for f in factors:
        dm = pd.get_dummies(s[f].astype(int), prefix=f, drop_first=True).astype(float)
        parts.append(dm.to_numpy())
        names += list(dm.columns)
    Wx = np.column_stack(parts) if parts else np.empty((len(s), 0))
    Y = s[y].to_numpy(float)
    X1 = s[endog].to_numpy(float) if endog else np.empty((len(s), 0))
    Z1 = s[instruments].to_numpy(float) if instruments else np.empty((len(s), 0))
    w = s[weights].to_numpy(float) if weights else None
    if w is not None:
        w = w / w.mean()

    n = len(s)
    if fe:
        g = s[fe].to_numpy()
        n_groups = int(pd.Series(g).nunique())
        Y = _wdemean(Y[:, None], g, w)[:, 0]
        Wx = _wdemean(Wx, g, w) if Wx.shape[1] else Wx
        X1 = _wdemean(X1, g, w) if X1.shape[1] else X1
        Z1 = _wdemean(Z1, g, w) if Z1.shape[1] else Z1
        partialled = n_groups  # FE dummies incl. the constant
    else:
        n_groups = None
        Wx = np.column_stack([np.ones(n), Wx])
        names = ["_cons"] + names
        partialled = 0

    # drop exogenous columns that are constant after demeaning
    keep = np.where(Wx.std(axis=0) > 1e-12)[0] if fe else np.arange(Wx.shape[1])
    Wx = Wx[:, keep]
    names = [names[i] for i in keep]

    X = np.column_stack([X1, Wx])
    Z = np.column_stack([Z1, Wx]) if endog else X
    xnames = list(endog) + names

    if w is not None:
        sw = np.sqrt(w)
        X, Z, Y = X * sw[:, None], Z * sw[:, None], Y * sw
        X1s, Z1s, Wxs = X1 * sw[:, None], Z1 * sw[:, None], Wx * sw[:, None]
    else:
        X1s, Z1s, Wxs = X1, Z1, Wx

    Xh = Z @ (np.linalg.pinv(Z.T @ Z) @ (Z.T @ X)) if endog else X
    A = np.linalg.pinv(Xh.T @ X)
    b = A @ (Xh.T @ Y)
    e = Y - X @ b
    k = X.shape[1]

    scores = Xh * e[:, None]
    n_clusters = None
    if cov in ("robust", "robust_dof"):
        V = A @ (scores.T @ scores) @ A.T
        if cov == "robust_dof":
            V = V * n / (n - k - partialled)
    elif cov == "cluster":
        cid = pd.factorize(s[cluster].to_numpy())[0]
        n_clusters = int(cid.max() + 1)
        sc = np.zeros((n_clusters, k))
        np.add.at(sc, cid, scores)
        V = A @ (sc.T @ sc) @ A.T
        # Stata-style small-sample factor (N-1)/(N-K) * M/(M-1). Absorbed fixed
        # effects count towards K only if they are not nested within clusters
        # (the reghdfe/ivreghdfe convention).
        k_eff = k
        if fe:
            nested = s.groupby(fe)[cluster].nunique().max() == 1
            if not nested:
                k_eff += partialled
        V = V * (n - 1) / (n - k_eff) * n_clusters / (n_clusters - 1)
    else:
        raise ValueError(cov)
    se = np.sqrt(np.diag(V))

    # R-squared after partialling out the fixed effects (ivreg2 reports this
    # as the centred R2 when partial() is used)
    if w is not None:
        ybar = 0.0 if fe else np.average(s[y].to_numpy(float), weights=w)
        yt = (Y / np.sqrt(w)) - ybar
        tss = np.sum(w * yt**2)
    else:
        yt = Y if fe else Y - Y.mean()
        tss = yt @ yt
    r2 = 1 - (e @ e) / tss if tss > 0 else None

    fit = Fit(
        params=dict(zip(xnames, b)),
        se=dict(zip(xnames, se)),
        nobs=n,
        n_groups=n_groups,
        n_clusters=n_clusters,
        r2_partial=float(r2) if r2 is not None else None,
        cov_type=cov,
    )

    # first-stage diagnostics for the 1 endogenous / 1 instrument case
    if len(endog) == 1 and len(instruments) == 1:
        xt = _resid(X1s[:, 0], Wxs)
        zt = _resid(Z1s[:, 0], Wxs)
        pi = (zt @ xt) / (zt @ zt)
        u = xt - pi * zt
        if cov == "cluster":
            cid = pd.factorize(s[cluster].to_numpy())[0]
            m = cid.max() + 1
            s_u = np.zeros(m)
            np.add.at(s_u, cid, zt * u)
            s_x = np.zeros(m)
            np.add.at(s_x, cid, zt * xt)
            v_pi = np.sum(s_u**2) / (zt @ zt) ** 2
            lm = (zt @ xt) ** 2 / np.sum(s_x**2)
        else:
            v_pi = np.sum(zt**2 * u**2) / (zt @ zt) ** 2
            lm = (zt @ xt) ** 2 / np.sum(zt**2 * xt**2)
        n_exog = Wx.shape[1]
        L = 1 + n_exog - (0 if fe else 1)  # excluded + included, excl. constant
        dof = (n - L - (partialled if fe else 1)) / n
        fit.kp_lm = float(lm)
        fit.kp_wald_f = float(pi**2 / v_pi * dof)
        fit.first_stage_coef = float(pi)
    return fit


def percentiles(series: pd.Series) -> dict:
    q = series.quantile([0.10, 0.25, 0.50, 0.75, 0.90])
    return {
        "p10": float(q.loc[0.10]),
        "p25": float(q.loc[0.25]),
        "p50": float(q.loc[0.50]),
        "p75": float(q.loc[0.75]),
        "p90": float(q.loc[0.90]),
        "sd": float(series.std()),
        "mean": float(series.mean()),
    }
