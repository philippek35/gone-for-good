"""Build the small JSON files that the PS4 website reads.

Usage (from the project root):

    python pipeline/build_data.py --raw data_raw --out site/data

Inputs are the authors' replication files (Baccini & Weymouth 2021,
Harvard Dataverse doi:10.7910/DVN/UW8G4Y), unchanged:
    data_raw/county_level.dta, data_raw/individual_level.dta, data_raw/anes_level.dta

Outputs (all aggregates or regression summaries; no individual survey rows and
no county-level rows are written):
    meta.json            input hashes, versions, build time
    states.json          county averages by state and election (tile map)
    binscatter.json      binned county means for the descriptive chart
    firststage.json      binned instrument-vs-layoffs means + Table A1 correlations
    results_county.json  county-level regressions (Table 2, Table 6 cols 3-4 and
                         our variations), with published values where they exist
    results_voters.json  individual-level regressions (Tables 3 and 4) and ANES
                         (Table 5)
    replication_status.json  one line per published number we compared

PS3 hand-over: if the group's verified Stata output should replace a value,
add rows to pipeline/ps3_overrides.csv (see README) and rerun this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimators import fit_linear, percentiles  # noqa: E402

HERE = Path(__file__).resolve().parent

STATES = {  # FIPS -> (postal, name); contiguous US + DC as in the county file
    1: ("AL", "Alabama"), 4: ("AZ", "Arizona"), 5: ("AR", "Arkansas"), 6: ("CA", "California"),
    8: ("CO", "Colorado"), 9: ("CT", "Connecticut"), 10: ("DE", "Delaware"),
    11: ("DC", "District of Columbia"), 12: ("FL", "Florida"), 13: ("GA", "Georgia"),
    16: ("ID", "Idaho"), 17: ("IL", "Illinois"), 18: ("IN", "Indiana"), 19: ("IA", "Iowa"),
    20: ("KS", "Kansas"), 21: ("KY", "Kentucky"), 22: ("LA", "Louisiana"), 23: ("ME", "Maine"),
    24: ("MD", "Maryland"), 25: ("MA", "Massachusetts"), 26: ("MI", "Michigan"),
    27: ("MN", "Minnesota"), 28: ("MS", "Mississippi"), 29: ("MO", "Missouri"),
    30: ("MT", "Montana"), 31: ("NE", "Nebraska"), 32: ("NV", "Nevada"),
    33: ("NH", "New Hampshire"), 34: ("NJ", "New Jersey"), 35: ("NM", "New Mexico"),
    36: ("NY", "New York"), 37: ("NC", "North Carolina"), 38: ("ND", "North Dakota"),
    39: ("OH", "Ohio"), 40: ("OK", "Oklahoma"), 41: ("OR", "Oregon"), 42: ("PA", "Pennsylvania"),
    44: ("RI", "Rhode Island"), 45: ("SC", "South Carolina"), 46: ("SD", "South Dakota"),
    47: ("TN", "Tennessee"), 48: ("TX", "Texas"), 49: ("UT", "Utah"), 50: ("VT", "Vermont"),
    51: ("VA", "Virginia"), 53: ("WA", "Washington"), 54: ("WV", "West Virginia"),
    55: ("WI", "Wisconsin"), 56: ("WY", "Wyoming"),
}

MEASURES = {
    "all": "msl_pc4y2",
    "white": "msl_w_pc4y2",
    "nonwhite": "msl_nw_pc4y2",
}
BASE = ["LAU_unemp_rate_4y", "pers_m_total_share_4y", "pers_coll_share_4y"]
CONTROL_SETS = {
    "base": [],
    "white": ["white_counties_4y"],
    "service": ["white_counties_4y", "msl_service_pc4y"],
}
INFERENCE = {
    "robust": dict(cov="robust", cluster=None),
    "cz": dict(cov="cluster", cluster="id_cz"),
    "state": dict(cov="cluster", cluster="state_fips"),
}


def rnd(x, k=6):
    if x is None:
        return None
    if isinstance(x, (float, np.floating)) and (math.isnan(x) or math.isinf(x)):
        return None
    return round(float(x), k)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def p_normal(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2))


def coef_block(fit, term, label):
    b, se = fit.params[term], fit.se[term]
    return {
        "term": term,
        "label": label,
        "b": rnd(b),
        "se": rnd(se),
        "ci_lo": rnd(b - 1.959964 * se),
        "ci_hi": rnd(b + 1.959964 * se),
        "z": rnd(b / se, 3),
        "p": rnd(p_normal(b / se), 5),
    }


def decimals(v: str) -> int:
    v = str(v)
    return len(v.split(".")[1]) if "." in v else 0


def matches(ours, pub_str) -> bool | None:
    if pub_str in (None, "") or (isinstance(pub_str, float) and math.isnan(pub_str)):
        return None
    pub = float(pub_str)
    # equal after rounding to the printed decimals; diagnostics such as F
    # statistics may also differ by a relative 5e-5 (floating point / dof details)
    tol = max(0.5 * 10 ** (-decimals(pub_str)) + 1e-9, 5e-5 * abs(pub))
    return abs(float(ours) - pub) <= tol


# ---------------------------------------------------------------- county ----
def county_results(cty: pd.DataFrame, published: pd.DataFrame, status_rows: list) -> dict:
    labels = {
        "msl_pc4y2": "Manufacturing layoffs (all workers)",
        "msl_w_pc4y2": "Manufacturing layoffs of white workers",
        "msl_nw_pc4y2": "Manufacturing layoffs of non-white workers",
    }
    pub_map = {  # (year, measure, controls) -> published (table, column)
        (2016, "all", "base"): ("T2", "1"),
        (2016, "all", "white"): ("T2", "2"),
        (2016, "all", "service"): ("T2", "3"),
        (2016, "race", "base"): ("T2", "4"),
        (2016, "race", "white"): ("T2", "5"),
        (2016, "race", "service"): ("T2", "6"),
        (2008, "race", "base"): ("T6", "3"),
        (2012, "race", "base"): ("T6", "4"),
    }
    specs = []
    for year in (2016, 2012, 2008):
        d = cty[cty.year == year].copy()
        for measure in ("all", "race"):
            for ctrl_key, ctrl in CONTROL_SETS.items():
                if "msl_service_pc4y" in ctrl and d.msl_service_pc4y.notna().sum() == 0:
                    continue  # service layoffs are not available for 2008
                for method in ("iv", "ols"):
                    for inf_key, inf in INFERENCE.items():
                        if measure == "all":
                            endog, inst, extra = ["msl_pc4y2"], ["bartik_leo5"], []
                        else:
                            endog, inst, extra = ["msl_w_pc4y2"], ["bartik_leo5_w2"], ["msl_nw_pc4y2"]
                        exog = BASE + ctrl + extra
                        if method == "ols":
                            fit = fit_linear(d, "ddem_votes_pct1", exog + endog, fe="id_state",
                                             keep_rows_with=inst, **inf)
                        else:
                            fit = fit_linear(d, "ddem_votes_pct1", exog, endog, inst,
                                             fe="id_state", **inf)
                        terms = endog + extra
                        # estimation sample, for effect-size translation
                        cols = ["ddem_votes_pct1"] + exog + endog + inst + ["id_state"]
                        if inf["cluster"]:
                            cols.append(inf["cluster"])
                        samp = d[cols].dropna()
                        dist = {t: percentiles(samp[t]) for t in terms}
                        spec = {
                            "id": f"{year}_{measure}_{ctrl_key}_{method}_{inf_key}",
                            "year": year,
                            "measure": measure,
                            "controls": ctrl_key,
                            "method": method,
                            "inference": inf_key,
                            "nobs": fit.nobs,
                            "n_states": fit.n_groups,
                            "n_clusters": fit.n_clusters,
                            "r2_partial": rnd(fit.r2_partial, 4),
                            "kp_lm": rnd(fit.kp_lm, 2) if method == "iv" else None,
                            "kp_wald_f": rnd(fit.kp_wald_f, 2) if method == "iv" else None,
                            "first_stage_coef": rnd(fit.first_stage_coef, 3) if method == "iv" else None,
                            "coefs": [coef_block(fit, t, labels[t]) for t in terms],
                            "dist": {t: {k: rnd(v, 6) for k, v in dd.items()} for t, dd in dist.items()},
                            "published": None,
                        }
                        key = (year, measure, ctrl_key)
                        if key in pub_map and method == "iv" and inf_key == "robust":
                            tab, col = pub_map[key]
                            rows = published[(published.table == tab) & (published.column == col)]
                            pubs = []
                            for _, r in rows.iterrows():
                                ours = fit.params[r.term]
                                ok_b = matches(ours, r.b)
                                ok_se = matches(fit.se[r.term], r.se)
                                pubs.append({"term": r.term, "b": float(r.b), "se": float(r.se),
                                             "match_b": ok_b, "match_se": ok_se})
                                status_rows.append(dict(table=tab, column=col, term=r.term,
                                                        quantity="coefficient", published=r.b,
                                                        ours=rnd(ours, 5), match=ok_b))
                                status_rows.append(dict(table=tab, column=col, term=r.term,
                                                        quantity="standard error", published=r.se,
                                                        ours=rnd(fit.se[r.term], 5), match=ok_se,
                                                        convention="heteroskedasticity-robust"))
                            r0 = rows.iloc[0]
                            other = {
                                "nobs": (r0.nobs, fit.nobs),
                                "r2": (r0.r2, fit.r2_partial),
                                "kp_lm": (r0.kp_lm, fit.kp_lm),
                                "kp_wald_f": (r0.kp_wald_f, fit.kp_wald_f),
                            }
                            checks = {}
                            for q, (pv, ov) in other.items():
                                m = matches(ov, pv)
                                checks[q] = {"published": float(pv), "ours": rnd(ov, 4), "match": m}
                                status_rows.append(dict(table=tab, column=col, term="",
                                                        quantity=q, published=pv,
                                                        ours=rnd(ov, 4), match=m))
                            all_ok = all(p["match_b"] and p["match_se"] for p in pubs) and all(
                                c["match"] for c in checks.values())
                            spec["published"] = {"table": tab, "column": int(col), "coefs": pubs,
                                                 "stats": checks, "all_match": bool(all_ok)}
                        specs.append(spec)
    return {
        "outcome": "Change in the Democratic candidate's two-party vote share since the previous presidential election",
        "units": {
            "outcome": "share (0-1); multiply by 100 for percentage points",
            "layoffs": "manufacturing layoffs over the four years before the election per worker in the county; multiply by 100 for layoffs per 100 workers",
            "coefficient": "percentage points of vote-share change per additional layoff per 100 workers",
        },
        "specs": specs,
    }


# ---------------------------------------------------------- individual ----
def voter_results(ind: pd.DataFrame, anes: pd.DataFrame, published: pd.DataFrame,
                  status_rows: list) -> dict:
    d = ind[ind.year == 2016].copy()
    base_ctrl = ["white", "unempl_white", "gender_white", "educ_white", "age", "age_white", "sen_white"]
    factors = ["gender", "educ", "approval_sen1"]
    demo = ["male_white", "coll_white", "white_counties_white"]
    t3 = {
        "1": ("vote_dem", base_ctrl),
        "2": ("vote_dem", base_ctrl + demo),
        "3": ("vote_dem", base_ctrl + demo + ["it_white_serv"]),
        "4": ("voting", base_ctrl),
    }
    t3_labels = {"white": "White respondent (vs non-white)",
                 "it_white": "White respondent × manufacturing layoffs"}
    out = {"table3": [], "table4": [], "table5": []}
    pub = published.copy()

    def add_status(tab, col, term, q, pv, ov, convention=""):
        m = matches(ov, pv)
        status_rows.append(dict(table=tab, column=col, term=term, quantity=q,
                                published=pv, ours=rnd(ov, 5), match=m, convention=convention))
        return m

    for col, (y, ctrl) in t3.items():
        variants = {}
        for cov in ("robust_dof", "cluster"):
            fit = fit_linear(d, y, ctrl, ["it_white"], ["it_white_instr"], factors=factors,
                             fe="pan_id", cov=cov, cluster="pan_id" if cov == "cluster" else None,
                             drop_singletons=True)
            variants[cov] = {
                "coefs": [coef_block(fit, t, t3_labels[t]) for t in ("it_white", "white")],
                "nobs": fit.nobs, "n_counties": fit.n_groups,
                "kp_lm": rnd(fit.kp_lm, 2), "kp_wald_f": rnd(fit.kp_wald_f, 2),
            }
            if cov == "cluster":
                samp = d[[y, "it_white", "it_white_instr", "pan_id"] + ctrl + factors].dropna()
                samp = samp[samp.groupby("pan_id").pan_id.transform("size") > 1]
                # county layoffs faced by respondents in the estimation sample
                dist = percentiles(d.loc[samp.index, "msl_pc4y2"].dropna())
        rows = pub[(pub.table == "T3") & (pub.column == col)]
        pubs = []
        for _, r in rows.iterrows():
            ours_dof = next(c for c in variants["robust_dof"]["coefs"] if c["term"] == r.term)
            ours_cl = next(c for c in variants["cluster"]["coefs"] if c["term"] == r.term)
            mb = add_status("T3", col, r.term, "coefficient", r.b, ours_cl["b"])
            ms_dof = add_status("T3", col, r.term, "standard error", r.se, ours_dof["se"],
                                "heteroskedasticity-robust with dof correction (NOT clustered)")
            ms_cl = matches(ours_cl["se"], r.se)
            pubs.append({"term": r.term, "b": float(r.b), "se": float(r.se), "match_b": mb,
                         "se_matches_robust_dof": ms_dof, "se_matches_cluster": ms_cl})
        r0 = rows.iloc[0]
        add_status("T3", col, "", "nobs", r0.nobs, variants["cluster"]["nobs"])
        if r0.n_groups != "":
            add_status("T3", col, "", "counties", r0.n_groups, variants["cluster"]["n_counties"])
        add_status("T3", col, "", "kp_lm", r0.kp_lm, variants["cluster"]["kp_lm"], "clustered by county")
        out["table3"].append({
            "column": int(col), "outcome": y,
            "spec": {"1": "baseline", "2": "demography", "3": "service", "4": "baseline"}[col],
            "variants": variants, "published": pubs,
            "published_stats": {"nobs": float(r0.nobs),
                                "n_counties": None if r0.n_groups == "" else float(r0.n_groups),
                                "kp_lm": float(r0.kp_lm), "kp_wald_f": float(r0.kp_wald_f)},
            "layoff_dist": {k: rnd(v, 6) for k, v in dist.items()},
        })

    # Table 4: race-specific interactions (whites omitted)
    grp = ["black", "his", "asian", "native", "mixed", "other", "me"]
    glabel = {"black": "Black", "his": "Hispanic", "asian": "Asian", "native": "Native American",
              "mixed": "Mixed race", "other": "Other", "me": "Middle Eastern"}
    c1 = [f"it_{g}_{v}" for v in ("unempl", "gender", "age", "educ", "sen") for g in grp]
    c2 = [f"it_{g}_{v}" for v in ("coll", "male") for g in grp] + [f"it_{g}_whitec" for g in grp if g != "me"]
    c3 = [f"it_{g}_serv" for g in grp]
    races = [f"race{i}" for i in range(12, 19)]
    endog = [f"it_{g}" for g in grp]
    inst = [f"it_{g}_instr" for g in grp]
    t4 = {"1": ("vote_dem", c1), "2": ("vote_dem", c1 + c2), "3": ("vote_dem", c1 + c2 + c3),
          "4": ("voting", c1)}
    for col, (y, ctrl) in t4.items():
        variants = {}
        for cov in ("robust_dof", "cluster"):
            fit = fit_linear(d, y, ctrl + races, endog, inst, fe="pan_id", cov=cov,
                             cluster="pan_id" if cov == "cluster" else None, drop_singletons=True)
            variants[cov] = {
                "coefs": [coef_block(fit, f"it_{g}", f"{glabel[g]} respondent × manufacturing layoffs")
                          for g in grp],
                "nobs": fit.nobs, "n_counties": fit.n_groups,
            }
        rows = pub[(pub.table == "T4") & (pub.column == col)]
        pubs = []
        for _, r in rows.iterrows():
            ours_cl = next(c for c in variants["cluster"]["coefs"] if c["term"] == r.term)
            ours_dof = next(c for c in variants["robust_dof"]["coefs"] if c["term"] == r.term)
            mb = add_status("T4", col, r.term, "coefficient", r.b, ours_cl["b"])
            ms_cl = add_status("T4", col, r.term, "standard error", r.se, ours_cl["se"],
                               "clustered by county")
            ms_dof = matches(ours_dof["se"], r.se)
            pubs.append({"term": r.term, "b": float(r.b), "se": float(r.se), "match_b": mb,
                         "se_matches_cluster": ms_cl, "se_matches_robust_dof": ms_dof})
        out["table4"].append({"column": int(col), "outcome": y,
                              "spec": {"1": "baseline", "2": "demography", "3": "service", "4": "baseline"}[col],
                              "variants": variants, "published": pubs})

    # Table 5: ANES mechanisms (weighted 2SLS, district FE, robust SE)
    t5 = {"1": "econ_worse", "2": "rightwrong_track_recoded", "3": "opportunity_ahead_rec", "4": "negecon"}
    t5_label = {
        "econ_worse": "National economy compared with previous years (variable 'econ_worse'; label says 'better')",
        "rightwrong_track_recoded": "Country is on the right track",
        "opportunity_ahead_rec": "Opportunity in the US to get ahead",
        "negecon": "Own family better off financially than previous years",
    }
    ctrl5 = ["white_new", "gender", "unemployed", "college", "union", "ideology", "working_class_alignment"]
    for col, y in t5.items():
        fit = fit_linear(anes, y, ctrl5, ["it5"], ["it_instr5"], fe="id_district",
                         weights="V160101w", cov="robust")
        blocks = [coef_block(fit, "it5", "White respondent × manufacturing layoffs (district average)"),
                  coef_block(fit, "white_new", "White respondent")]
        rows = pub[(pub.table == "T5") & (pub.column == col)]
        pubs = []
        for _, r in rows.iterrows():
            ours = next(c for c in blocks if c["term"] == r.term)
            mb = add_status("T5", col, r.term, "coefficient", r.b, ours["b"])
            ms = add_status("T5", col, r.term, "standard error", r.se, ours["se"], "heteroskedasticity-robust")
            pubs.append({"term": r.term, "b": float(r.b), "se": float(r.se), "match_b": mb, "match_se": ms})
        add_status("T5", col, "", "nobs", rows.iloc[0].nobs, fit.nobs)
        out["table5"].append({"column": int(col), "outcome": y, "label": t5_label[y],
                              "coefs": blocks, "nobs": fit.nobs, "n_districts": fit.n_groups,
                              "published": pubs})
    return out


# ------------------------------------------------------------ descriptive --
def equal_count_bins(x: np.ndarray, y: np.ndarray, n_bins: int) -> list[dict]:
    order = np.argsort(x, kind="mergesort")
    bins = []
    for idx in np.array_split(order, n_bins):
        if len(idx) == 0:
            continue
        bins.append({
            "x": rnd(x[idx].mean(), 4), "y": rnd(y[idx].mean(), 4), "n": int(len(idx)),
            "x_min": rnd(x[idx].min(), 4), "x_max": rnd(x[idx].max(), 4),
        })
    return bins


def ols_slope(x: np.ndarray, y: np.ndarray) -> dict:
    xc, yc = x - x.mean(), y - y.mean()
    b = (xc @ yc) / (xc @ xc)
    e = yc - b * xc
    se = math.sqrt(np.sum(xc**2 * e**2)) / (xc @ xc)
    r = float(np.corrcoef(x, y)[0, 1])
    return {"slope": rnd(b, 4), "se": rnd(se, 4), "r": rnd(r, 3),
            "ci_lo": rnd(b - 1.959964 * se, 4), "ci_hi": rnd(b + 1.959964 * se, 4)}


def binscatter(cty: pd.DataFrame) -> dict:
    out = {}
    samples = {
        "all": lambda s: s,
        "mostly_white": lambda s: s[s.white_counties_4y >= 0.9],
        "diverse": lambda s: s[s.white_counties_4y < 0.9],
    }
    for year in (2016, 2012, 2008):
        d = cty[cty.year == year]
        for mkey, var in MEASURES.items():
            base = d[[var, "ddem_votes_pct1", "state_fips", "white_counties_4y"]].dropna(
                subset=[var, "ddem_votes_pct1"]).copy()
            base["x"] = base[var] * 100
            base["y"] = base["ddem_votes_pct1"] * 100
            for view in ("raw", "within"):
                v = base.copy()
                if view == "within":
                    # deviations from the state average, computed on the full sample
                    v["x"] = v.x - v.groupby("state_fips").x.transform("mean")
                    v["y"] = v.y - v.groupby("state_fips").y.transform("mean")
                for skey, f in samples.items():
                    s = f(v.dropna(subset=["white_counties_4y"]) if skey != "all" else v)
                    x, y = s.x.to_numpy(), s.y.to_numpy()
                    entry = {"n": int(len(s)), "fit": ols_slope(x, y),
                             "x_mean": rnd(x.mean(), 4), "y_mean": rnd(y.mean(), 4),
                             "bins": {}}
                    for nb in (10, 25, 50):
                        if len(s) / nb >= 10:
                            entry["bins"][str(nb)] = equal_count_bins(x, y, nb)
                    out[f"{year}|{mkey}|{view}|{skey}"] = entry
    return {
        "x_units": "manufacturing layoffs per 100 workers in the four years before the election",
        "y_units": "change in Democratic two-party vote share, percentage points",
        "note": "Each point is the average of an equal-sized group of counties sorted by layoffs. 'within' subtracts each state's county average from both variables.",
        "series": out,
    }


def states_summary(cty: pd.DataFrame) -> dict:
    columns = {f"layoffs_{key}": col for key, col in MEASURES.items()}
    columns["dem_change"] = "ddem_votes_pct1"

    def measures(frame):
        return {
            **{key: rnd(frame[col].mean() * 100, 9) for key, col in columns.items()},
            "n_valid": {key: int(frame[col].count()) for key, col in columns.items()},
        }

    out = {}
    for year in (2008, 2012, 2016):
        d = cty[cty.year == year]
        rows = []
        for fips, g in d.groupby("state_fips"):
            postal, name = STATES[int(fips)]
            rows.append({
                "fips": int(fips), "postal": postal, "name": name, "n_counties": int(len(g)),
                **measures(g),
                "dem_share": rnd(g.dem_votes_pct1.mean() * 100, 3),
            })
        nat = {"n_counties": int(len(d)), **measures(d)}
        out[str(year)] = {"states": rows, "national": nat}
    return {"note": "Simple averages across a state's counties (each county counts once, regardless of population).",
            "years": out}


def first_stage(cty: pd.DataFrame) -> dict:
    d = cty[cty.year == 2016]
    out = {}
    for key, (inst, endog) in {"all": ("bartik_leo5", "msl_pc4y2"),
                               "white": ("bartik_leo5_w2", "msl_w_pc4y2")}.items():
        s = d[[inst, endog, "state_fips"]].dropna().copy()
        s["x"] = s[inst] / s[inst].mean()
        s["y"] = s[endog] * 100
        entry = {"n": int(len(s)), "fit": ols_slope(s.x.to_numpy(), s.y.to_numpy()),
                 "bins": equal_count_bins(s.x.to_numpy(), s.y.to_numpy(), 25)}
        out[key] = entry
    corr_vars = {
        "LAU_unemp_rate_4y": "Unemployment rate",
        "pers_m_total_share_4y": "Share of men",
        "pers_coll_share_4y": "Share with a college degree",
        "white_counties_4y": "White population share",
        "msl_service_pc4y": "Service-sector layoffs",
    }
    s = d[["bartik_leo5"] + list(corr_vars)].dropna()
    corrs = [{"var": v, "label": lab, "r": rnd(s.bartik_leo5.corr(s[v]), 3)} for v, lab in corr_vars.items()]
    # simple pre-period check: does the 2016 instrument line up with earlier swings?
    wide = cty.pivot_table(index="pan_id", columns="year", values=["bartik_leo5", "ddem_votes_pct1"])
    earlier = []
    for yr, lab in ((2012, "2008 to 2012"), (2008, "2004 to 2008")):
        pair = wide[[("bartik_leo5", 2016), ("ddem_votes_pct1", yr)]].dropna()
        earlier.append({"period": lab, "n": int(len(pair)),
                        "r": rnd(pair.iloc[:, 0].corr(pair.iloc[:, 1]), 3)})
    return {"x_units": "instrument relative to the average county (1 = average)",
            "y_units": "manufacturing layoffs per 100 workers, 2012-2015",
            "series": out, "correlations": {"n": int(len(s)), "rows": corrs},
            "earlier_swings": earlier}


def apply_overrides(results: dict, path: Path) -> list:
    """Placeholder hook for verified PS3 Stata output (see README)."""
    if not path.exists():
        return []
    ov = pd.read_csv(path)
    applied = []
    idx = {s["id"]: s for s in results["specs"]}
    for _, r in ov.iterrows():
        spec = idx.get(r.spec_id)
        if spec is None:
            continue
        for c in spec["coefs"]:
            if c["term"] == r.term:
                c["ps3"] = {"b": float(r.b), "se": float(r.se), "source": str(r.source)}
                applied.append(f"{r.spec_id}:{r.term}")
    return applied


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data_raw")
    ap.add_argument("--out", default="site/data")
    ap.add_argument("--states-only", action="store_true",
                    help="Rebuild only the state explorer using the county file and pandas.")
    args = ap.parse_args()
    raw, out = Path(args.raw), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.states_only:
        columns = ["year", "state_fips", *MEASURES.values(), "ddem_votes_pct1", "dem_votes_pct1"]
        frame = pd.read_stata(raw / "county_level.dta", columns=columns, convert_categoricals=False)
        # Accumulate means in double precision, as in the full pyreadstat build.
        states = states_summary(frame.astype("float64"))
        (out / "states.json").write_text(json.dumps(states, ensure_ascii=False, separators=(",", ":"),
                                                   allow_nan=False), encoding="utf-8")
        print(f"Wrote {out / 'states.json'}")
        return

    import pyreadstat

    files = {k: raw / f"{k}.dta" for k in ("county_level", "individual_level", "anes_level")}
    for k, p in files.items():
        if not p.exists():
            sys.exit(f"Missing {p}. Extract the replication archive into {raw}/ first.")

    cty, _ = pyreadstat.read_dta(files["county_level"])
    ind, _ = pyreadstat.read_dta(files["individual_level"])
    anes, _ = pyreadstat.read_dta(files["anes_level"])
    # keep everything as text so that the number of printed decimals is known
    published = pd.read_csv(HERE / "published_estimates.csv", dtype=str, keep_default_na=False)

    status_rows: list = []
    county = county_results(cty, published, status_rows)
    county["ps3_overrides_applied"] = apply_overrides(county, HERE / "ps3_overrides.csv")
    voters = voter_results(ind, anes, published, status_rows)

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, list):
            return [clean(v) for v in o]
        if isinstance(o, (float, np.floating)) and (math.isnan(o) or math.isinf(o)):
            return None
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o

    def dump(name, obj):
        with open(out / name, "w", encoding="utf-8") as f:
            json.dump(clean(obj), f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

    dump("results_county.json", county)
    dump("results_voters.json", voters)
    dump("binscatter.json", binscatter(cty))
    dump("states.json", states_summary(cty))
    dump("firststage.json", first_stage(cty))
    status = pd.DataFrame(status_rows)
    dump("replication_status.json", {"rows": status.to_dict("records")})
    status.to_csv(HERE / "replication_status.csv", index=False)
    dump("meta.json", {
        "built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "inputs": {k: {"file": p.name, "sha256": sha256(p)} for k, p in files.items()},
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
        "pyreadstat": pyreadstat.__version__,
    })
    n_match = int(status["match"].fillna(False).astype(bool).sum())
    print(f"Wrote {out}/ — {len(county['specs'])} county specifications; "
          f"{n_match}/{len(status)} published numbers reproduced within tolerance "
          "(strict count: python pipeline/compare_published.py).")
    mism = status[status["match"] == False]  # noqa: E712
    if len(mism):
        print("Not reproduced (see replication_status.csv):")
        print(mism.to_string(index=False))


if __name__ == "__main__":
    main()
