"""Assemble every number the website shows into src/lib/data/.

Inputs (pipeline/):
  published_tables.csv  - the paper's printed tables          (published_tables.py)
  group_results.csv     - our group's PS3 notebook outputs    (group_results.py)
  extension_check.csv   - local re-estimate of the extension  (extension_check.py)
  --descriptive DIR     - states.json and binscatter.json     (build_data.py --out DIR)

Outputs (src/lib/data/):
  site.json    - figures/tables data and the registry of inline numbers, each with its source
  states.json  - state averages for the tile map (copied unchanged)

Then writes NUMBERS.md (registry + where each number is used in src/).

Usage (from the repository root):
  python pipeline/build_site_data.py --descriptive path/to/build_data/output
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "src" / "lib" / "data"
ML = "Manufacturing Layoffs"
MINUS = "−"

GROUP_REPO = "https://github.com/GorillaTj/Empirical-Methods-Problem-Set-03"
COMMIT = "2b601aa"
PAPER = "Baccini & Weymouth (2021)"


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(text):
    t = (text or "").replace(MINUS, "-").replace("–", "-").strip()
    m = re.match(r"^\(?(-?\d[\d,]*(?:\.\d+)?)\)?(\**)$", t)
    if not m:
        return None, ""
    return float(m.group(1).replace(",", "")), m.group(2)


def show(x, digits):
    s = f"{abs(x):,.{digits}f}"
    return (MINUS if x < 0 and float(s.replace(",", "")) != 0 else "") + s


class Cells:
    def __init__(self, rows, kind):
        self.kind = kind
        self.map = {(r["table"], r["column"], r["row"]): r for r in rows}

    def get(self, table, col, row):
        r = self.map.get((table, col, row))
        if r is None:
            return None
        v, stars = num(r["text"])
        return {"v": v, "stars": stars, "text": r["text"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--descriptive", required=True,
                    help="folder with states.json and binscatter.json from build_data.py")
    args = ap.parse_args()
    desc = Path(args.descriptive)

    pub = Cells(read("published_tables.csv"), "published")
    grp = Cells(read("group_results.csv"), "group")
    ext = {r["model"]: r for r in read("extension_check.csv")}
    page = {r["table"]: (r["pdf_page"], r["printed_page"]) for r in read("published_tables.csv")}
    cell = {r["table"]: r["cell"] for r in read("group_results.csv")}

    registry = {}

    def reg(key, value, digits, source, locator, status="verified", display=None, note=""):
        registry[key] = {
            "value": value,
            "display": display if display is not None else show(value, digits),
            "source": source, "locator": locator, "status": status, "note": note,
        }

    def both(table, col, row):
        """Published and group cell; the site's 'value' is the group's, checked against the paper."""
        p, g = pub.get(table, col, row), grp.get(table, col, row)
        return p, g

    def reg_coef(key, table, col, row, digits, use="group"):
        p, g = both(table, col, row)
        src = g if use == "group" else p
        same = p is not None and g is not None and round(g["v"], digits) == round(p["v"], digits)
        if same:
            status = "verified"
        elif use == "published":
            status = "printed value; our replication differs (see DISCREPANCIES)"
        else:
            status = "our replication; differs from the printed value (see DISCREPANCIES)"
        loc = (f"paper {table} col {col}, '{row}', printed p. {page[table][1]}; "
               f"group notebook cell {cell.get(table, '?')} @ {COMMIT}")
        reg(key, src["v"], digits, "published + our replication" if same else use, loc, status)

    # ---------------------------------------------------------------- county (Table 2, Table 6)
    county_specs = []
    spec_meta = [
        ("T2", "(1)", "2016", "all", "Baseline"),
        ("T2", "(2)", "2016", "all", "+ white population share"),
        ("T2", "(3)", "2016", "all", "+ white share + service layoffs"),
        ("T2", "(4)", "2016", "split", "Baseline"),
        ("T2", "(5)", "2016", "split", "+ white population share"),
        ("T2", "(6)", "2016", "split", "+ white share + service layoffs"),
        ("T6", "(4)", "2012", "split", "Single election"),
        ("T6", "(3)", "2008", "split", "Single election"),
    ]
    for table, col, election, whose, label in spec_meta:
        terms = [ML] if whose == "all" else [f"White {ML}", f"Non-white {ML}"]
        rows = []
        for term in terms:
            p_b, g_b = both(table, col, term)
            p_se, g_se = both(table, col, f"{term} (SE)")
            rows.append({
                "term": {ML: "all", f"White {ML}": "white", f"Non-white {ML}": "nonwhite"}[term],
                "published": {"b": p_b["v"], "se": p_se["v"], "stars": p_b["stars"]},
                "group": {"b": g_b["v"], "se": g_se["v"], "stars": g_b["stars"]},
            })
        nobs_p, nobs_g = both(table, col, "Observations")
        county_specs.append({
            "id": f"{table}{col}", "table": table, "column": col, "election": election,
            "whose": whose, "label": label,
            "controls": {k: (pub.get(table, col, k) or {"text": ""})["text"] for k in
                         ("White population share", "Service layoffs")},
            "fe": "State" if table == "T2" else "State",
            "nobs": {"published": nobs_p["v"], "group": nobs_g["v"]},
            "rows": rows,
            "source": {"paper": f"Table {table[1]} col. {col}, p. {page[table][1]}",
                       "group": f"notebook cell {cell[table]}"},
        })

    # ---------------------------------------------------------------- survey (Table 3)
    survey = []
    for col in ("(1)", "(2)", "(3)", "(4)"):
        r = {}
        for term, key in ((f"White × {ML}", "interaction"), ("White", "white")):
            p_b, g_b = both("T3", col, term)
            p_se, g_se = both("T3", col, f"{term} (SE)")
            r[key] = {"b": g_b["v"], "b_published": p_b["v"],
                      "se_published": p_se["v"], "se_clustered": g_se["v"],
                      "stars_published": p_b["stars"], "stars_group": g_b["stars"]}
        n_p, n_g = both("T3", col, "Observations")
        c_p, c_g = both("T3", col, "Number of counties")
        survey.append({
            "column": col, "outcome": "Voted for Clinton" if col != "(4)" else "Voted at all",
            "controls": {k: pub.get("T3", col, k)["text"] for k in
                         ("Demography controls", "White population share", "Service layoffs")},
            "nobs": {"published": n_p["v"], "group": n_g["v"]},
            "counties": {"published": c_p["v"], "group": c_g["v"]}, **r,
        })

    # Full-precision values for the survey chart come from the local rebuild (build_data.py),
    # checked here against the printed digits: robust-with-dof SEs = the paper's printed SEs,
    # county-clustered SEs = the group notebook's.
    voters = json.loads((desc / "results_voters.json").read_text(encoding="utf-8"))
    for col_entry in survey:
        k = int(col_entry["column"].strip("()"))
        local = next(t for t in voters["table3"] if t["column"] == k)
        full = {}
        for var in ("cluster", "robust_dof"):
            for c in local["variants"][var]["coefs"]:
                key = {"it_white": "interaction", "white": "white"}[c["term"]]
                full.setdefault(key, {})[var] = {kk: c[kk] for kk in ("b", "se", "p", "ci_lo", "ci_hi")}
        for key in ("interaction", "white"):
            term = col_entry[key]
            f = full[key]
            assert round(f["cluster"]["b"], 2) == term["b"], (k, key, "b")
            assert round(f["cluster"]["se"], 3) == term["se_clustered"], (k, key, "se cluster")
            assert round(f["robust_dof"]["se"], 3) == term["se_published"], (k, key, "se printed")
            term["full"] = f

    # ---------------------------------------------------------------- extension
    ext_rows = []
    for gl, ll in (("Baseline", "Baseline (Table 3 col. 3)"), ("State x White", "State x White")):
        g = {k: grp.get("EXT", gl, k)["v"] for k in
             ("Coefficient", "Clustered SE", "p-value", "95% CI lower", "95% CI upper",
              "Observations", "Counties")}
        local = ext[ll]
        ext_rows.append({
            "model": gl, "b": g["Coefficient"], "se": g["Clustered SE"], "p": g["p-value"],
            "lo": g["95% CI lower"], "hi": g["95% CI upper"],
            "nobs": int(g["Observations"]), "counties": int(g["Counties"]),
            "local_check": {"b": float(local["coef"]), "se": float(local["se_cluster"]),
                            "p": float(local["p_t"]), "lo": float(local["ci_low_t"]),
                            "hi": float(local["ci_high_t"])},
        })
    for r in ext_rows:
        for k in ("b", "se", "p", "lo", "hi"):
            assert round(r[k], 4) == round(r["local_check"][k], 4), (r["model"], k)

    # ---------------------------------------------------------------- descriptive data
    states = json.loads((desc / "states.json").read_text(encoding="utf-8"))
    bins = json.loads((desc / "binscatter.json").read_text(encoding="utf-8"))
    deciles = {}
    for whose in ("all", "white", "nonwhite"):
        s = bins["series"][f"2016|{whose}|raw|all"]
        deciles[whose] = {"n": s["n"], "bins": [{k: b[k] for k in ("x", "y", "n", "x_min", "x_max")}
                                                for b in s["bins"]["10"]]}
    nat = states["years"]["2016"]["national"]

    # ---------------------------------------------------------------- inline numbers
    reg_coef("t2c1_all_b", "T2", "(1)", ML, 3)
    reg_coef("t2c4_white_b", "T2", "(4)", f"White {ML}", 3)
    reg_coef("t2c4_white_se", "T2", "(4)", f"White {ML} (SE)", 3)
    reg_coef("t2c4_nonwhite_b", "T2", "(4)", f"Non-white {ML}", 3)
    reg_coef("t2c5_white_b", "T2", "(5)", f"White {ML}", 3)
    reg_coef("t2c6_white_b", "T2", "(6)", f"White {ML}", 3)
    reg_coef("t6c4_white_b", "T6", "(4)", f"White {ML}", 3)
    reg_coef("t6c3_white_b", "T6", "(3)", f"White {ML}", 3)
    reg_coef("t2c1_n", "T2", "(1)", "Observations", 0)
    reg_coef("t2c4_n", "T2", "(4)", "Observations", 0)
    p = pub.get("T2", "(4)", "Weak identification test")
    reg("t2c4_kpf", round(p["v"]), 0, "published",
        f"paper T2 col (4) weak identification test {p['text']}, printed p. {page['T2'][1]}; "
        "group 234.46 (DISCREPANCIES D4)", display=f"{round(p['v'])}")
    drop = (pub.get("T2", "(4)", f"White {ML}")["v"] - pub.get("T2", "(5)", f"White {ML}")["v"]) \
        / pub.get("T2", "(4)", f"White {ML}")["v"]
    reg("t2_drop_pct", round(100 * drop), 0, "our arithmetic on published values",
        "(0.234 - 0.145) / 0.234, Table 2 cols 4-5", display=f"{round(100 * drop)}%")

    reg_coef("t3c1_int_b", "T3", "(1)", f"White × {ML}", 2)
    reg_coef("t3c2_int_b", "T3", "(2)", f"White × {ML}", 2)
    reg_coef("t3c3_int_b", "T3", "(3)", f"White × {ML}", 2)
    reg_coef("t3c4_int_b", "T3", "(4)", f"White × {ML}", 2)
    reg_coef("t3c3_int_se_pub", "T3", "(3)", f"White × {ML} (SE)", 3, use="published")
    reg_coef("t3c3_int_se_grp", "T3", "(3)", f"White × {ML} (SE)", 3, use="group")
    reg_coef("t3c1_n", "T3", "(1)", "Observations", 0)
    reg_coef("t3c3_n", "T3", "(3)", "Observations", 0)
    reg_coef("t3c3_counties", "T3", "(3)", "Number of counties", 0)
    reg_coef("t4c1_black_int", "T4", "(1)", f"Black × {ML}", 2)
    reg_coef("t4c3_black_int", "T4", "(3)", f"Black × {ML}", 2)
    reg_coef("t5c1_int", "T5", "(1)", f"White × {ML}", 2)
    reg_coef("t5c2_int", "T5", "(2)", f"White × {ML}", 2)
    reg_coef("t5c3_int", "T5", "(3)", f"White × {ML}", 2)
    reg_coef("t5c4_int", "T5", "(4)", f"White × {ML}", 2)
    reg_coef("t1_white_emp_share", "T1", "White", "Employed share", 3)
    reg_coef("t1_white_loss_share", "T1", "White", "Job losses share", 3)

    # The notebook prints 4 decimals; rounding those again to 3 can go wrong
    # (-0.6035 -> -0.604, but the full value -0.603488 -> -0.603). Display values
    # therefore come from the full-precision local re-estimate, which equals the
    # notebook at every printed decimal (asserted above).
    c3 = next(c for c in survey if c["column"] == "(3)")["interaction"]["full"]
    reg("t3c3_p_printed", c3["robust_dof"]["p"], 3, "our arithmetic: printed SE (= non-clustered robust)",
        "build_data.py results_voters.json table3 col 3 robust_dof it_white p (normal)")
    reg("t3c3_p_cluster", c3["cluster"]["p"], 3, "our replication: county-clustered SE",
        "build_data.py results_voters.json table3 col 3 cluster it_white p (normal); group t-based 0.0682")
    # Columns 2 and 4: the printed SE would give three stars, the paper prints two (= clustered).
    for n in ("2", "4"):
        cf = next(c for c in survey if c["column"] == f"({n})")["interaction"]["full"]
        reg(f"t3c{n}_p_printed", cf["robust_dof"]["p"], 3, "our arithmetic: printed SE (= non-clustered robust)",
            f"build_data.py results_voters.json table3 col {n} robust_dof it_white p (normal)")
        reg(f"t3c{n}_p_cluster", cf["cluster"]["p"], 3, "our replication: county-clustered SE",
            f"build_data.py results_voters.json table3 col {n} cluster it_white p (normal)")

    reg("t3c3_z_printed", c3["robust_dof"]["b"] / c3["robust_dof"]["se"], 2,
        "our arithmetic", "b / printed SE, Table 3 col 3 (full precision)")
    reg("t3c3_z_cluster", c3["cluster"]["b"] / c3["cluster"]["se"], 2,
        "our arithmetic", "b / clustered SE, Table 3 col 3 (full precision)")
    reg("t3c3_b_full", c3["cluster"]["b"], 3, "our replication",
        "build_data.py results_voters.json table3 col 3 it_white b (= group -0.5130)")

    # exam question arithmetic on published values (Table 2 col 4)
    wb, ws = pub.get("T2", "(4)", f"White {ML}")["v"], pub.get("T2", "(4)", f"White {ML} (SE)")["v"]
    reg("q_t2c4_lo", wb - 1.96 * ws, 3, "our arithmetic on published values", "-0.234 - 1.96 x 0.033")
    reg("q_t2c4_hi", wb + 1.96 * ws, 3, "our arithmetic on published values", "-0.234 + 1.96 x 0.033")
    reg("q_t2c4_t", wb / ws, 1, "our arithmetic on published values", "-0.234 / 0.033")
    d0 = deciles["all"]["bins"]
    gapx = round(d0[-1]["x"], 1) - round(d0[0]["x"], 1)
    reg("q_dec_gap", gapx, 1, "our arithmetic on descriptive values", "17.4 - 0.4 (decile means, rounded)")
    reg("q_naive", abs(wb) * gapx, 2, "our arithmetic (the classmate's, deliberately wrong)",
        "0.234 x 17.0")

    loc_ext = (f"group notebook cell 18 @ {COMMIT} (4 dp); digits shown from the full-precision "
               "re-estimate in pipeline/extension_check.csv (identical to 4 dp)")
    b, s = ext_rows
    for pre, r in (("ext_base", b), ("ext_sw", s)):
        full = r["local_check"]
        for k in ("b", "se", "p", "lo", "hi"):
            reg(f"{pre}_{k}", full[k], 3, "our replication (group + local check)", loc_ext)
        for k in ("b", "lo", "hi"):
            r[k] = round(full[k], 6)
    reg("ext_n", b["nobs"], 0, "our replication", loc_ext)
    reg("ext_counties", b["counties"], 0, "our replication", loc_ext)
    reg("ext_state_terms", int(ext["State x White"]["state_terms"]), 0, "our replication",
        "pipeline/extension_check.csv state_terms (48 states in sample minus California; "
        "DC drops out: no senator, so approval_sen1 and sen_white are missing for all 192 DC respondents)")

    reg("desc_nat_layoffs_2016", nat["layoffs_all"], 1, "descriptive (our script)",
        "build_data.py -> states.json years.2016.national.layoffs_all (county average)")
    reg("desc_nat_counties_2016", nat["n_valid"]["layoffs_all"], 0, "descriptive (our script)",
        "states.json years.2016.national.n_valid.layoffs_all")
    reg("desc_nat_swing_2016", nat["dem_change"], 1, "descriptive (our script)",
        "states.json years.2016.national.dem_change (county average)")
    d = deciles["all"]["bins"]
    reg("desc_dec_low_y", d[0]["y"], 1, "descriptive (our script)",
        "binscatter.json 2016|all|raw|all bins[10][0].y")
    reg("desc_dec_high_y", d[-1]["y"], 1, "descriptive (our script)",
        "binscatter.json 2016|all|raw|all bins[10][9].y")
    reg("desc_dec_low_x", d[0]["x"], 1, "descriptive (our script)",
        "binscatter.json 2016|all|raw|all bins[10][0].x")
    reg("desc_dec_high_x", d[-1]["x"], 1, "descriptive (our script)",
        "binscatter.json 2016|all|raw|all bins[10][9].x")

    cmp = read("comparison.csv")
    reg("cmp_match", sum(r["status"] == "match" for r in cmp), 0, "our check",
        "pipeline/comparison.csv status == match")
    reg("cmp_total", len(cmp), 0, "our check", "pipeline/comparison.csv rows")

    site = {
        "generated": date.today().isoformat(),
        "sources": {"paper": PAPER, "group_repo": GROUP_REPO, "group_commit": COMMIT},
        "county": county_specs, "survey": survey, "extension": ext_rows,
        "deciles": deciles, "national2016": nat, "numbers": registry,
        # every printed table cell next to our replication's value (lead graphic)
        "comparison": [
            {"t": r["table"], "col": r["column"], "row": r["row"], "pub": r["published"],
             "grp": r["group"], "same": r["status"] == "match", "detail": r["detail"]}
            for r in cmp
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "site.json").write_text(json.dumps(site, indent=1, ensure_ascii=False), encoding="utf-8")
    shutil.copyfile(desc / "states.json", OUT / "states.json")
    print(f"site.json: {len(registry)} inline numbers, {len(county_specs)} county specs, "
          f"{len(survey)} survey columns, extension {len(ext_rows)} models -> {OUT}")
    write_numbers_md(registry, site)


def write_numbers_md(registry, site):
    used = {}
    for path in (ROOT / "src").rglob("*.svelte"):
        text = path.read_text(encoding="utf-8")
        for i, line in enumerate(text.splitlines(), 1):
            for k in re.findall(r"""\bk=["']([a-z0-9_]+)["']|\bn\(["']([a-z0-9_]+)["']\)""", line):
                k = k[0] or k[1]
                used.setdefault(k, []).append(f"{path.relative_to(ROOT).as_posix()}:{i}")
    lines = [
        "# NUMBERS",
        "",
        "Every number on the site, where it appears, and where it comes from.",
        f"Generated by `pipeline/build_site_data.py` on {date.today().isoformat()}; do not edit by hand.",
        "",
        "Inline numbers are rendered by `<N k=\"...\" />` from `src/lib/data/site.json`.",
        "Figures and tables read the same file (sections at the end).",
        "Status `verified` = our replication equals the printed value at the paper's decimals.",
        "",
        "## Inline numbers",
        "",
        "| Key | Shown as | Source | File and locator | Where on site | Status |",
        "|---|---|---|---|---|---|",
    ]
    for k, r in registry.items():
        where = "<br>".join(used.get(k, [])) or "not used yet"
        lines.append(f"| `{k}` | {r['display']} | {r['source']} | {r['locator']} | {where} | {r['status']} |")
    unknown = sorted(set(used) - set(registry))
    if unknown:
        lines += ["", "**Keys used on the site but missing from the registry:** " + ", ".join(unknown)]
    lines += [
        "",
        "## Figures and tables",
        "",
        "| Figure / table | Data | Source | Status |",
        "|---|---|---|---|",
        "| Tile map | `states.json` (state averages of county values) | descriptive, `build_data.py` from the authors' county file | verified (rebuild byte-identical) |",
        "| Decile chart | `site.json` deciles (2016, 10 equal groups of counties) | descriptive, `build_data.py` | verified (rebuild byte-identical) |",
        "| County results table and chart | `site.json` county (Table 2 cols 1-6, Table 6 cols 3-4) | published + group notebook cells 8 and 12 | verified: all cells equal except D4 (diagnostic, not shown) |",
        "| Intervals in the county chart | estimate ± 1.96 × SE | our arithmetic on published values | verified (arithmetic) |",
        "| Survey table | `site.json` survey (Table 3) | published + group notebook cell 9 | coefficients verified; SEs differ (D1), both shown |",
        "| Extension chart | `site.json` extension | group notebook cell 18 + local re-estimate | verified (identical to 4 dp) |",
        "| Lead graphic (every table number) | `site.json` comparison | `pipeline/comparison.csv`: printed cells vs group notebook | verified (same file as `cmp_match`) |",
        "| Imaginary county | made-up numbers | illustration | n/a |",
    ]
    (ROOT / "NUMBERS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"NUMBERS.md: {len(registry)} keys, {len(used)} used on site")


if __name__ == "__main__":
    main()
