"""Transcription of Tables 1-7 as printed in Baccini & Weymouth (2021), APSR 115(2).

Transcribed on 3 Dec 2026 from the author-hosted PDF
https://www.stephenweymouth.com/files/Baccini_Weymouth_APSR_May2021.pdf
(18 pages; SHA-256 E36D8D1F...BCD47B), via text extraction, digits checked by eye.
The PDF itself is not redistributed here.

Only numbers and row/column labels are recorded. Minus signs are normalised from
the printed en dash to "-". Row labels follow the group notebook's labels so the
two can be joined (pipeline/compare_published.py).

Run:  python pipeline/published_tables.py   -> pipeline/published_tables.csv
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML = "Manufacturing Layoffs"

# table -> (pdf page, printed page, columns)
META = {
    "T1": (7, 556, ["White", "Black", "Native American", "Asian", "Pacific Islander",
                    "Two or more race groups", "Hispanic or Latino"]),
    "T2": (9, 558, ["(1)", "(2)", "(3)", "(4)", "(5)", "(6)"]),
    "T3": (10, 559, ["(1)", "(2)", "(3)", "(4)"]),
    "T4": (11, 560, ["(1)", "(2)", "(3)", "(4)"]),
    "T5": (12, 561, ["(1)", "(2)", "(3)", "(4)"]),
    "T6": (14, 563, ["(1)", "(2)", "(3)", "(4)"]),
    "T7": (15, 564, ["(1)", "(2)", "(3)"]),
}

# Full rows: every column filled, values in column order.
FULL = {
    "T1": {
        "Employed": "9,887,194 1,197,335 106,496 772,880 27,029 161,081 1,779,685",
        "Employed share": "0.814 0.099 0.009 0.064 0.002 0.013 0.146",
        "Job losses": "253,064 43,544 7,098 24,842 1,784 10,173 68,439",
        "Job losses share": "0.743 0.128 0.021 0.073 0.005 0.030 0.201",
    },
    "T2": {
        "Observations": "3,068 3,066 3,065 2,767 2,766 2,765",
        "R-squared": "0.500 0.539 0.539 0.564 0.589 0.589",
        "Underidentification test": "323.11*** 318.80*** 294.13*** 267.80*** 237.76*** 239.53***",
        "Weak identification test": "535.22*** 526.16*** 468.62*** 234.47*** 205.82*** 195.23***",
        "Unemployment control": "Yes Yes Yes Yes Yes Yes",
        "Demography controls": "Yes Yes Yes Yes Yes Yes",
        "White population share": "No Yes Yes No Yes Yes",
        "Service layoffs": "No No Yes No No Yes",
        "State fixed effects": "Yes Yes Yes Yes Yes Yes",
    },
    "T3": {
        "White": "0.18*** -0.32** -0.33** 0.20***",
        "White (SE)": "(0.030) (0.074) (0.074) (0.031)",
        f"White × {ML}": "-0.64*** -0.67** -0.51* 0.71**",
        f"White × {ML} (SE)": "(0.213) (0.244) (0.257) (0.222)",
        "Number of counties": "2,233 2,232 2,231 2,232",
        "Observations": "63,605 63,591 63,582 63,605",
        "R-squared": "0.165 0.166 0.166 0.151",
        "Underidentification test": "206.04*** 139.70*** 134.69*** 206.04***",
        "Weak identification test": "1256.65*** 936.48*** 834.65*** 1256.65***",
        "Unemployment control": "Yes Yes Yes Yes",
        "Individual controls": "Yes Yes Yes Yes",
        "Demography controls": "No Yes Yes No",
        "White population share": "No Yes Yes No",
        "Service layoffs": "No No Yes No",
        "County fixed effects": "Yes Yes Yes Yes",
    },
    "T4": {
        "Black": "-0.62*** -0.09 -0.08 -0.75***",
        "Black (SE)": "(0.050) (0.142) (0.141) (0.047)",
        "Hispanic": "-0.33*** 0.06 0.07 -0.59***",
        "Hispanic (SE)": "(0.053) (0.130) (0.129) (0.048)",
        "Asian": "-0.30*** -0.21 -0.20 -0.40***",
        "Asian (SE)": "(0.080) (0.204) (0.201) (0.079)",
        "Native": "-0.22 -0.07 0.03 -0.35**",
        "Native (SE)": "(0.139) (0.293) (0.297) (0.153)",
        "Mixed": "-0.29*** 0.06 0.06 -0.33***",
        "Mixed (SE)": "(0.092) (0.217) (0.215) (0.090)",
        "Other": "-0.24** -0.08 -0.09 -0.34**",
        "Other (SE)": "(0.108) (0.241) (0.238) (0.133)",
        "Middle Eastern": "-0.54* -0.29 -0.13 -0.31",
        "Middle Eastern (SE)": "(0.319) (0.744) (0.744) (0.320)",
        f"Black × {ML}": "2.48*** 1.80*** 1.70*** -0.22",
        f"Black × {ML} (SE)": "(0.317) (0.376) (0.399) (0.443)",
        f"Hispanic × {ML}": "0.74* 0.33 0.24 -1.17***",
        f"Hispanic × {ML} (SE)": "(0.382) (0.410) (0.449) (0.442)",
        f"Asian × {ML}": "0.40 -0.05 -0.31 -1.06",
        f"Asian × {ML} (SE)": "(0.587) (0.626) (0.658) (0.834)",
        f"Native × {ML}": "-0.42 -1.47* -1.04 0.26",
        f"Native × {ML} (SE)": "(0.689) (0.787) (0.794) (1.004)",
        f"Mixed × {ML}": "-0.32 -0.59 -0.88 -0.76",
        f"Mixed × {ML} (SE)": "(0.621) (0.710) (0.737) (0.644)",
        f"Other × {ML}": "0.81 1.04 0.70 0.56",
        f"Other × {ML} (SE)": "(0.651) (0.745) (0.781) (0.860)",
        f"Middle Eastern × {ML}": "-0.07 -1.50 -1.96 -2.57*",
        f"Middle Eastern × {ML} (SE)": "(1.218) (1.470) (1.395) (1.408)",
        "Number of counties": "2,233 2,232 2,231 2,232",
        "Observations": "63,591 63,591 63,582 63,591",
        "R-squared": "0.098 0.100 0.100 0.094",
        "Underidentification test": "98.57*** 70.21*** 68.85*** 98.57***",
        "Weak identification test": "34.86*** 23.16*** 22.83*** 34.86***",
        "Unemployment control": "Yes Yes Yes Yes",
        "Individual controls": "Yes Yes Yes Yes",
        "Demography controls": "No Yes Yes No",
        "White population share": "No Yes Yes No",
        "Service layoffs": "No No Yes No",
        "County fixed effects": "Yes Yes Yes Yes",
    },
    "T5": {
        "White": "0.13 0.07 0.15 -0.05",
        "White (SE)": "(0.088) (0.098) (0.103) (0.084)",
        f"White × {ML}": "-3.73*** -2.83* -3.97** 0.79",
        f"White × {ML} (SE)": "(1.435) (1.678) (1.693) (1.404)",
        "Observations": "1,686 1,685 1,449 1,686",
        "R-squared": "0.119 0.168 0.044 0.085",
        "Underidentification test": "115.60*** 114.45*** 96.12*** 115.60***",
        "Weak identification test": "277.09*** 273.14*** 186.55*** 277.10***",
        "Individual controls": "Yes Yes Yes Yes",
        "District fixed effects": "Yes Yes Yes Yes",
    },
    "T6": {
        "Number of counties": "3,055 2,753 2,700 2,763",
        "Observations": "9,120 8,103 2,700 2,763",
        "R-squared": "0.009 0.010 0.087 0.073",
        "Underidentification test": "155.10*** 176.83*** 285.28*** 363.32***",
        "Weak identification test": "78.46*** 67.72*** 509.26*** 526.29***",
        "Unemployment control": "Yes Yes Yes Yes",
        "Demography controls": "Yes Yes Yes Yes",
        "White population share": "Yes Yes No No",
        "State fixed effects": "No No Yes Yes",
        "County fixed effects": "Yes Yes No No",
        "State-election fixed effects": "Yes Yes No No",
    },
    "T7": {
        "White": "-0.38*** 0.00 0.21***",
        "White (SE)": "(0.053) (0.058) (0.041)",
        f"White × {ML}": "-0.49*** -0.41 -0.39*",
        f"White × {ML} (SE)": "(0.176) (0.281) (0.225)",
        "Number of counties": "2,545 1,968 2,200",
        "Observations": "146,117 30,500 52,055",
        "R-squared": "0.153 0.139 0.161",
        "Underidentification test": "170.74*** 148.39*** 194.15***",
        "Weak identification test": "1422.80*** 439.85*** 1236.30***",
        "Unemployment control": "Yes Yes Yes",
        "Individual controls": "Yes Yes Yes",
        "Demography controls": "Yes No No",
        "White population share": "Yes No No",
        "County fixed effects": "No Yes Yes",
        "County-election fixed effects": "Yes No No",
    },
}

# Sparse rows (tables 2 and 6 leave cells empty): (table, row, column, text)
SPARSE = [
    ("T2", ML, "(1)", "-0.066***"), ("T2", f"{ML} (SE)", "(1)", "(0.019)"),
    ("T2", ML, "(2)", "-0.044**"), ("T2", f"{ML} (SE)", "(2)", "(0.018)"),
    ("T2", ML, "(3)", "-0.043**"), ("T2", f"{ML} (SE)", "(3)", "(0.019)"),
    ("T2", f"White {ML}", "(4)", "-0.234***"), ("T2", f"White {ML} (SE)", "(4)", "(0.033)"),
    ("T2", f"White {ML}", "(5)", "-0.145***"), ("T2", f"White {ML} (SE)", "(5)", "(0.035)"),
    ("T2", f"White {ML}", "(6)", "-0.151***"), ("T2", f"White {ML} (SE)", "(6)", "(0.036)"),
    ("T2", f"Non-white {ML}", "(4)", "0.185***"), ("T2", f"Non-white {ML} (SE)", "(4)", "(0.034)"),
    ("T2", f"Non-white {ML}", "(5)", "0.131***"), ("T2", f"Non-white {ML} (SE)", "(5)", "(0.032)"),
    ("T2", f"Non-white {ML}", "(6)", "0.132***"), ("T2", f"Non-white {ML} (SE)", "(6)", "(0.032)"),
    ("T6", ML, "(1)", "0.154***"), ("T6", f"{ML} (SE)", "(1)", "(0.037)"),
    ("T6", f"White {ML}", "(2)", "0.264***"), ("T6", f"White {ML} (SE)", "(2)", "(0.054)"),
    ("T6", f"White {ML}", "(3)", "-0.018"), ("T6", f"White {ML} (SE)", "(3)", "(0.024)"),
    ("T6", f"White {ML}", "(4)", "-0.102***"), ("T6", f"White {ML} (SE)", "(4)", "(0.019)"),
    ("T6", f"Non-white {ML}", "(2)", "-0.144***"), ("T6", f"Non-white {ML} (SE)", "(2)", "(0.035)"),
    ("T6", f"Non-white {ML}", "(3)", "0.092***"), ("T6", f"Non-white {ML} (SE)", "(3)", "(0.022)"),
    ("T6", f"Non-white {ML}", "(4)", "0.103***"), ("T6", f"Non-white {ML} (SE)", "(4)", "(0.017)"),
    ("T6", f"{ML} × Dem. incumbent", "(1)", "-0.044**"),
    ("T6", f"{ML} × Dem. incumbent (SE)", "(1)", "(0.020)"),
    ("T6", f"White {ML} × Dem. incumbent", "(2)", "-0.072**"),
    ("T6", f"White {ML} × Dem. incumbent (SE)", "(2)", "(0.036)"),
    ("T6", f"Non-white {ML} × Dem. incumbent", "(2)", "0.026"),
    ("T6", f"Non-white {ML} × Dem. incumbent (SE)", "(2)", "(0.023)"),
]

NOTES = {
    "T2": "2SLS with robust standard errors; unit = county; state FE. Printed note says '*p < 0.01' for one star (typo in the paper; read as p < 0.1).",
    "T3": "Note says: 2SLS with robust standard errors clustered by county.",
    "T4": "Note says: 2SLS with robust standard errors clustered by county; whites are the excluded category.",
    "T5": "ANES 2016; 2SLS with robust standard errors; weighted on pre-election weight; district FE.",
    "T6": "Clustered by county in (1)-(2); robust in (3)-(4).",
    "T7": "Robust standard errors clustered by county.",
}


def main():
    rows = []
    for table, (pdf_page, printed, cols) in META.items():
        for label, line in FULL.get(table, {}).items():
            vals = line.split()
            assert len(vals) == len(cols), (table, label, vals)
            for col, text in zip(cols, vals):
                rows.append((table, col, label, text, pdf_page, printed))
    for table, label, col, text in SPARSE:
        pdf_page, printed, cols = META[table]
        assert col in cols
        rows.append((table, col, label, text, pdf_page, printed))
    out = HERE / "published_tables.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["table", "column", "row", "text", "pdf_page", "printed_page", "table_note"])
        for r in rows:
            w.writerow([*r, NOTES.get(r[0], "")])
    print(f"{len(rows)} published cells -> {out}")


if __name__ == "__main__":
    main()
