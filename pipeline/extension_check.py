"""Independent re-estimate of our group's extension (State x White interactions).

The group's PS3 notebook adds, to Table 3 column 3 of Baccini & Weymouth (2021),
one interaction White x state for every state except the most frequent one
(California, FIPS 6), so that the White x layoffs effect is identified only from
differences *within* states. This script re-estimates both models with our own
estimator (pipeline/estimators.py), so the extension numbers on the website do
not depend on a single implementation.

Inference follows the group notebook: county-clustered standard errors with the
small-sample factor, t distribution with (counties - 1) degrees of freedom.
Normal-based p-values are printed alongside.

Usage (from the repository root):
    python pipeline/extension_check.py --raw path/to/folder/with/individual_level.dta

Writes pipeline/extension_check.csv.
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import pyreadstat

from estimators import fit_linear

HERE = Path(__file__).resolve().parent

BASE_CTRL = ["white", "unempl_white", "gender_white", "educ_white", "age", "age_white", "sen_white"]
DEMO = ["male_white", "coll_white", "white_counties_white"]
FACTORS = ["gender", "educ", "approval_sen1"]
COL3 = BASE_CTRL + DEMO + ["it_white_serv"]


# --- Student t without SciPy -------------------------------------------------
def _betacf(a, b, x, itmax=500, eps=1e-15):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c; c = c if abs(c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c; c = c if abs(c) > 1e-300 else 1e-300
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def t_two_sided_p(stat, df):
    return _betai(df / 2, 0.5, df / (df + stat * stat))


def t_crit(df, level=0.95):
    lo, hi = 0.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_two_sided_p(mid, df) > 1 - level:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def normal_two_sided_p(stat):
    return math.erfc(abs(stat) / math.sqrt(2))


# --- Models -------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="folder holding individual_level.dta (authors' package)")
    ap.add_argument("--out", default=str(HERE / "extension_check.csv"))
    args = ap.parse_args()

    ind, _ = pyreadstat.read_dta(str(Path(args.raw) / "individual_level.dta"))
    d = ind[ind.year == 2016].copy()
    needed = ["vote_dem", "it_white", "it_white_instr", "pan_id", "state_fips", "msl_pc4y2"] + COL3 + FACTORS
    d = d.dropna(subset=needed)
    d = d[d.groupby("pan_id").pan_id.transform("size") > 1]  # drop singleton counties
    assert d.groupby("pan_id").state_fips.nunique().max() == 1, "a county spans two states"

    counts = d.groupby("state_fips").size()
    ref = counts.idxmax()
    terms = []
    for s in sorted(counts.index):
        if s == ref:
            continue
        name = f"white_state_{int(s)}"
        d[name] = d["white"] * (d["state_fips"] == s).astype(float)
        terms.append(name)

    rows = []
    for label, ctrl in (("Baseline (Table 3 col. 3)", COL3), ("State x White", COL3 + terms)):
        fit = fit_linear(d, "vote_dem", ctrl, ["it_white"], ["it_white_instr"], factors=FACTORS,
                         fe="pan_id", cov="cluster", cluster="pan_id", drop_singletons=True)
        b, se = float(fit.params["it_white"]), float(fit.se["it_white"])
        g = fit.n_clusters
        df = g - 1
        crit = t_crit(df)
        stat = b / se
        rows.append({
            "model": label, "coef": b, "se_cluster": se,
            "p_t": t_two_sided_p(stat, df), "p_normal": normal_two_sided_p(stat),
            "ci_low_t": b - crit * se, "ci_high_t": b + crit * se, "t_crit": crit,
            "nobs": fit.nobs, "counties": g, "kp_wald_f": fit.kp_wald_f, "kp_lm": fit.kp_lm,
            "reference_state_fips": int(ref), "state_terms": len(terms) if "State" in label else 0,
        })

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['model']:<28} b={r['coef']:.4f} se={r['se_cluster']:.4f} p_t={r['p_t']:.4f} "
              f"p_norm={r['p_normal']:.4f} CI=[{r['ci_low_t']:.4f}, {r['ci_high_t']:.4f}] "
              f"N={r['nobs']} G={r['counties']} KP-F={r['kp_wald_f']:.2f} KP-LM={r['kp_lm']:.2f}")
    print(f"-> {args.out}")


if __name__ == "__main__":
    main()
