"""Read our group's PS3 replication results from the notebook's saved outputs.

Source of truth for "our replication" on the website: the group repository
https://github.com/GorillaTj/Empirical-Methods-Problem-Set-03 at a pinned commit.
The notebook is not re-run here; we read the tables it printed (HTML outputs),
so every value keeps a pointer to the notebook cell that produced it.

Usage (from the repository root):

    python pipeline/group_results.py                 # download the pinned notebook
    python pipeline/group_results.py --notebook path/to/replicate_gone_for_good_final.ipynb

Writes pipeline/group_results.csv (one row per printed table cell).
Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "GorillaTj/Empirical-Methods-Problem-Set-03"
COMMIT = "2b601aa45014d21a8bc8ba6e5c69c0c1bbe5a33f"
NOTEBOOK = "replicate_gone_for_good_final.ipynb"
# The notebook's SHA-256 is pinned in pipeline/group_notebook.sha256 on first run;
# later runs refuse to continue if the notebook bytes differ.

# Notebook cell index -> what it prints (checked by hand against the notebook).
CELLS = {
    7: "T1",    # Table 1: employment and job losses by race
    8: "T2",    # Table 2: county 2SLS, 2016
    9: "T3",    # Table 3: CCES 2SLS, county FE, county-clustered SE
    10: "T4",   # Table 4: CCES by race
    11: "T5",   # Table 5: ANES
    12: "T6",   # Table 6: panel and 2008/2012
    13: "T7",   # Table 7: CCES pooled and 2008/2012
    18: "EXT",  # Extension: Table 3 col. 3 with state x white interactions (transposed)
}


class TableParser(HTMLParser):
    """Collect the first <table> as a list of rows of (tag, text)."""

    def __init__(self):
        super().__init__()
        self.rows: list[list[tuple[str, str]]] = []
        self._row: list[tuple[str, str]] | None = None
        self._cell: str | None = None
        self._tag = ""

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell, self._tag = "", tag

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._row is not None and self._cell is not None:
            self._row.append((self._tag, " ".join(self._cell.split())))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell += data


NUM = re.compile(r"^\(?(-?\d[\d,]*\.?\d*(?:e-?\d+)?)\)?(\**)$")


def parse_value(text: str):
    """Return (number or None, stars, is_parenthesised)."""
    t = text.replace("−", "-").strip()
    m = NUM.match(t)
    if not m:
        return None, "", False
    return float(m.group(1).replace(",", "")), m.group(2), t.startswith("(")


def load_notebook(path: str | None) -> tuple[dict, bytes]:
    if path:
        raw = Path(path).read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{NOTEBOOK}"
        req = urllib.request.Request(url, headers={"User-Agent": "ps4-site-build"})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
    return json.loads(raw.decode("utf-8")), raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notebook", help="local copy of the notebook (default: download pinned commit)")
    ap.add_argument("--out", default=str(HERE / "group_results.csv"))
    args = ap.parse_args()

    nb, raw = load_notebook(args.notebook)
    digest = hashlib.sha256(raw).hexdigest()
    pinned = (HERE / "group_notebook.sha256")
    if pinned.exists():
        want = pinned.read_text().split()[0]
        if want != digest:
            sys.exit(f"Notebook hash {digest} differs from pinned {want}. "
                     "The group notebook changed; review before updating the pin.")
    else:
        pinned.write_text(f"{digest}  {NOTEBOOK} @ {COMMIT}\n")

    records = []
    for idx, table in CELLS.items():
        cell = nb["cells"][idx]
        html = next((("".join(o["data"]["text/html"]))
                     for o in cell.get("outputs", []) if "text/html" in o.get("data", {})), None)
        if html is None:
            sys.exit(f"cell {idx} has no HTML table output")
        p = TableParser()
        p.feed(html)
        header = [t for _, t in p.rows[0]][1:]
        for row in p.rows[1:]:
            if not row or row[0][0] != "th":
                continue
            label = row[0][1]
            if label == "" or label in ("Variable", "Model"):
                continue
            for col, (_, text) in zip(header, row[1:]):
                value, stars, paren = parse_value(text)
                records.append({
                    "table": table, "cell": idx, "column": col, "row": label,
                    "text": text, "value": "" if value is None else repr(value),
                    "stars": stars, "parenthesised": paren,
                })

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
    print(f"Read {len(records)} printed values from {NOTEBOOK} @ {COMMIT[:7]} (sha256 {digest[:12]}…) "
          f"-> {args.out}")


if __name__ == "__main__":
    main()
