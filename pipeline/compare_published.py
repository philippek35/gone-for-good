"""Strict comparison: published tables vs our group's notebook vs our local rebuild.

Inputs (all in pipeline/):
  published_tables.csv   transcription of the paper's Tables 1-7 (published_tables.py)
  group_results.csv      values printed in the group notebook (group_results.py)
  replication_status.csv local rebuild of Tables 2-5 (build_data.py)

Rule: a value "matches" only if it is identical after rounding to the number of
decimals printed in the paper (round half up). Stars are compared for
coefficients. No tolerance beyond that.

Writes pipeline/comparison.csv and prints a summary.
"""
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUM = re.compile(r"^\(?(-?\d[\d,]*(?:\.\d+)?)\)?(\**)$")


def parse(text):
    t = (text or "").replace("−", "-").replace("–", "-").strip()
    m = NUM.match(t)
    if not m:
        return None, "", t
    return Decimal(m.group(1).replace(",", "")), m.group(2), t


def decimals(d: Decimal) -> int:
    return max(0, -d.as_tuple().exponent)


def rounded(x: Decimal, places: int) -> Decimal:
    return x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    pub = read("published_tables.csv")
    grp = {(r["table"], r["column"], r["row"]): r for r in read("group_results.csv")}
    out = []
    for p in pub:
        key = (p["table"], p["column"], p["row"])
        pv, ps, ptxt = parse(p["text"])
        g = grp.get(key)
        rec = {"table": key[0], "column": key[1], "row": key[2], "published": p["text"],
               "group": g["text"] if g else "", "status": "", "detail": "",
               "pdf_page": p["pdf_page"], "printed_page": p["printed_page"],
               "group_cell": g["cell"] if g else ""}
        if g is None:
            rec["status"] = "not in group output"
        else:
            gv, gs, gtxt = parse(g["text"])
            if pv is None or gv is None:
                rec["status"] = "match" if ptxt == gtxt else "differs"
            else:
                same_value = rounded(gv, decimals(pv)) == pv
                coef = not key[2].endswith("(SE)") and not any(
                    s in key[2] for s in ("Observations", "counties", "R-squared", "test",
                                          "Employed", "Job losses"))
                same_stars = (gs == ps) if coef else True
                if same_value and same_stars:
                    rec["status"] = "match"
                else:
                    rec["status"] = "differs"
                    parts = []
                    if not same_value:
                        parts.append(f"value {gtxt} vs published {ptxt} "
                                     f"(diff {gv - pv:+})")
                    if not same_stars:
                        parts.append(f"stars '{gs}' vs published '{ps}'")
                    rec["detail"] = "; ".join(parts)
        out.append(rec)

    with open(HERE / "comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    by = defaultdict(Counter)
    for r in out:
        by[r["table"]][r["status"]] += 1
    print("Group notebook vs published (strict):")
    for t in sorted(by):
        print(f"  {t}: " + ", ".join(f"{k} {v}" for k, v in sorted(by[t].items())))
    print("Differences:")
    for r in out:
        if r["status"] == "differs":
            print(f"  {r['table']} {r['column']} {r['row']}: {r['detail'] or (r['group'] + ' vs ' + r['published'])}")

    # Local rebuild, strict rounding to published decimals
    status = HERE / "replication_status.csv"
    if status.exists():
        rows = read("replication_status.csv")
        strict = Counter()
        misses = []
        for r in rows:
            pv, _, _ = parse(r["published"])
            ov = Decimal(r["ours"]) if r["ours"] not in ("", "nan") else None
            if pv is None or ov is None:
                strict["unparsed"] += 1
                continue
            ok = rounded(ov, decimals(pv)) == pv
            strict["match" if ok else "differs"] += 1
            if not ok:
                misses.append(f"  {r['table']} col {r['column']} {r['term']} {r['quantity']}: "
                              f"ours {r['ours']} vs published {r['published']} ({r['convention']})")
        print(f"Local rebuild vs published (strict): {dict(strict)}")
        print("\n".join(misses))


if __name__ == "__main__":
    main()
