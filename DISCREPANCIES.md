# DISCREPANCIES

Where two sources disagree. Sources:

- **Published**: the paper's printed tables (author PDF, transcribed in `pipeline/published_tables.py`).
- **Group**: our PS3 notebook, commit `2b601aa` (parsed by `pipeline/group_results.py`).
- **Local**: my rebuild in `pipeline/` (`build_data.py`, `extension_check.py`).

Full cell-by-cell check: `pipeline/comparison.csv` (run `python pipeline/compare_published.py`).
Rule: values match only if equal after rounding to the paper's printed decimals. No other tolerance.

**Headline:** 448 of 465 published cells match the group notebook exactly. The local rebuild matches 128 of 129 published values it covers. **Group and local never disagree on a coefficient, standard error, p-value, sample size or confidence interval.** The only group-vs-local difference is a weak-instrument diagnostic (D5).

Status: `open` = needs your decision · `resolved` = settled by a check, no decision needed · `noted` = shown on site as a footnote.

| # | What | Value A | Value B | Likely cause | Site treatment | Status |
|---|---|---|---|---|---|---|
| D1 | Table 3 standard errors, all 4 columns | Published: interaction 0.213 / 0.244 / 0.257 / 0.222; White 0.030 / 0.074 / 0.074 / 0.031 | Group = local (county-clustered): 0.230 / 0.267 / 0.281 / 0.305; White 0.042 / 0.093 / 0.091 / 0.036 | Local unclustered robust SEs (with dof correction) reproduce the printed numbers exactly. The table note (p. 559) and the deposited do-file (`individual_level.do` lines 65-75, `cluster(pan_id)`) both say clustered. The printed stars on the interaction agree with the clustered SEs, not the printed ones (col. 2: printed SE gives p = 0.006, \*\*\*; clustered gives p = 0.012, \*\*; paper prints \*\*). We don't know why; we only say what we found. | Table 3 shows both SEs side by side, with significance and p-value under each; its chart starts on the printed SEs and a switch shows the clustered ones. Text: "The printed standard errors are smaller than the county-clustered ones that the paper's note and the authors' code call for." No claim about why. | **open** (framing: STATUS decision 3) |
| D2 | Table 3 stars on "White", cols 2-3 | Published \*\* | Group \*\*\* | Coefficient / SE gives p < 0.001 under either SE, so \*\*\* is what the printed numbers imply. | Group value; footnote. | noted |
| D3 | Sample counts | Published: T3 col 4 and T4 col 4 counties 2,232; T4 cols 1 and 4 observations 63,591 | Group: 2,233 and 63,605 (local: same as group) | Unknown. Group coefficients in these columns match the paper exactly. T3 col 1 (same sample definition as T3 col 4) prints 2,233 / 63,605, so a copy slip in the paper is plausible, not shown. | Group value; footnote "paper prints 2,232". | noted |
| D4 | Last digit of three diagnostics | Published: T2 col 4 KP Wald F 234.47; T5 col 1 KP Wald F 277.09; T7 col 3 KP LM 194.15 | Group: 234.46; 277.10; 194.14. Local T2 col 4: 234.4649 | Rounding of values close to a half (local 234.4649). Immaterial: all far above any weak-instrument threshold. | Diagnostics appear only in the method note, rounded to whole numbers ("about 234"), so the last digit never shows. | resolved |
| D5 | Weak-instrument F, individual level (local only) | Group = published: T3 1256.65 / 936.48 / 834.65; extension 834.65 → 601.66 | Local: 1213.07 / 904.00 / 805.71; extension 805.71 → 580.78 | My estimator's clustered KP Wald F uses a different degrees-of-freedom factor (ratio ≈ 1.036 in every column; likely counts the absorbed county effects). Coefficients, SEs, p-values and KP LM are identical. | Not shown on site. NUMBERS uses group/published. | resolved (local tool limitation) |
| D6 | "129 of 129" in the earlier builds | 129 of 129 (lenient tolerance in `build_data.py`) | 128 of 129 (strict) | The lenient rule counted 234.4649 vs 234.47 as a match (see D4). | Site says "matches the paper" only for values that pass the strict rule. | resolved |
| D7 | PS3 report, introduction | "from -0.051 to -0.49" | Notebook: -0.5130 → -0.0492 | Typo in the report (digits swapped between the two numbers). The report's body and CI (-0.603 to 0.505) are correct: local recheck gives -0.60349 and 0.50511. | Site uses -0.513 → -0.049. | resolved (tell the group) |
| D8 | Extension p-values | Group: 0.0682 / 0.8619 (t with counties-1 df) | Normal approximation: 0.0681 / 0.8618 | Different reference distribution; local recheck reproduces both. | Group (t-based) values. | resolved |
| D10 | Size of the drop when white population share is added (county level) | Paper text (p. 557): "reduces the magnitude of the coefficient on White Manufacturing Layoffs by roughly 25%" | Paper's own Table 2: -0.234 → -0.145, a 38% drop (our arithmetic) | Unknown; the text may refer to another comparison. | Section 06 states the table's numbers, gives 38% as our arithmetic and says the paper's text describes the drop as roughly 25%. | noted |
| D11 | Table 5, column 1 outcome | Column header (p. 561): "US economy better than previous years" | Table note: "(1) Is the US economy worse than in previous years?" | Header and note point in opposite directions. The paper's text (p. 561: white respondents in hard-hit districts "are significantly more likely to believe the economy is worsening") and the negative coefficient (-3.73) fit the header. | Site follows the header and the text: "less likely to say the national economy had improved". | noted |
| D9 | Star legend in the paper | Printed: "\*p < 0.01" for one star (Tables 2-7) | Convention: \*p < 0.1 | Typo in the paper's notes. | Our tables carry their own legend. | noted |

## Not a discrepancy, but checked

- Extension (State × White): group and local agree to 4 decimals on coefficient, SE, p, CI, N = 63,582, counties = 2,231, KP LM; reference state FIPS 6 (California), 47 state × White terms.
- Earlier worry that the extension CI was rounded inconsistently: resolved. Notebook -0.6035 is itself rounded; full precision -0.603488 rounds to -0.603, as in the PS3 report. (PLAN.md's "-0.604" was this double-rounding error; the site takes its digits from the full-precision recheck.)
- Tables 1, 6 and 7 (not in the local pipeline): group matches every published cell except D4's T7 col 3 last digit.
