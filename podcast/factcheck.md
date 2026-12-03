# Podcast fact check

Checked 3 Dec 2026 for `script.md`. Claim numbers match the square brackets in the script.

## Sources used, and what was not inspected

- **The paper:** Baccini and Weymouth (2021), APSR 115(2), 550–567. Read in the authors' PDF
  (`Baccini_Weymouth_APSR_May2021.pdf`, 18 pages, the published version with journal page
  numbers; PDF page n = journal page 549 + n). Text extracted with pypdf and searched; the
  passages cited below were read in full. The online appendix was **not** inspected.
- **Our numbers:** `src/lib/data/site.json` (registry built by `pipeline/build_site_data.py`;
  every key used here has status "verified" or is a documented discrepancy).
- **The website text** as of commit 5ab9924 plus the landing changes of 3 Dec (the same wording
  the group reviews).
- Not re-run for this script: the group notebook and the authors' replication package. The
  script uses only numbers already in the registry.

## Claims

| # | Claim in the script | Source | Status |
|---|---|---|---|
| 1 | Counties with the most factory layoffs swung furthest from the Democrats in 2016, on average | registry `desc_dec_low_y` −5.3, `desc_dec_high_y` −8.0 (tenths of counties, no controls); the top tenth has the most negative mean of all ten | checked; descriptive only, said so in part 4 |
| 2 | Re-ran from the authors' files; much held exactly; one part less well than printed | site sections 01, 05, 08; `cmp_match` 448 | checked |
| 3 | Voices are AI; script drafted with AI and checked; every number is on the site | site section 12 ("Use of AI"); this file | checked; the group must confirm it reviewed the script before release |
| 4 | Authors, year, journal, title | paper p. 550 header | checked |
| 5 | Question: layoffs 2012–2015, vote 2016, different for white and non-white voters | paper p. 550 (abstract, introduction); site 01 | checked |
| 6 | Status threat; "address economic distress and defend racial hierarchy"; voters of colour may move towards progressive candidates | paper p. 550 (abstract: "favor candidates they believe will address economic distress and defend racial hierarchy"); p. 552 (voters of colour, "progressive candidates") | checked; the strong wording is attributed to the authors |
| 7 | Layoffs over the four years before an election, divided by the workforce in an earlier year | site 02; paper p. 555, note 22 (denominator lagged by five years) | checked; the script does not name the year because the lag's reference point is not spelled out in the text we read |
| 8 | Census data record the worker's race; "white" means non-Hispanic white | paper p. 554 (Quarterly Workforce Indicators, US Census Bureau); p. 555, note 23 | checked |
| 9 | Average county: about 6.3 layoffs per 100 workers before 2016 | registry `desc_nat_layoffs_2016` 6.3 (plain county average, 3,068 counties) | checked |
| 10 | Highest state averages: Indiana, Alabama, South Carolina | `src/lib/data/states.json`, 2016: 9.48, 9.18, 8.92 (county averages) | checked |
| 11 | Least-hit tenth −5.3 points, most-hit tenth −8 points | registry `desc_dec_low_y`, `desc_dec_high_y` | checked |
| 12 | Factory counties differ in age, education, racial make-up | site 03 (our framing of confounding) | reasoning, not a finding; worded as "could" |
| 13 | Instrument: 2011 manufacturing share times manufacturing layoffs in the rest of the country | paper p. 550 (shift-share, Bartik 1991); site 04 (equations 2–4) | checked |
| 14 | First-stage test statistic about 234; worry below 10 | registry `t2c4_kpf` (234.47, Table 2 col. 4, p. 558); paper p. 557, note 35 ("F statistic is always much larger than 10") | checked |
| 15 | Exclusion restriction cannot be tested | econometrics; site 04, Table 1 | checked |
| 16 | Main county model, within states: −0.234 (white), +0.185 (non-white); "just under a quarter of a percentage point" | registry `t2c4_white_b`, `t2c4_nonwhite_b`; Table 2 note (state fixed effects); units as in exam question 1a (shares, so 0.234 points per one layoff per 100 workers) | checked |
| 17 | Group rewrote the code in Python on the authors' data; every county coefficient and SE matches | site 05; `pipeline/comparison.csv` | checked |
| 18 | 448 of 465 numbers match; most of the rest are survey standard errors | registry `cmp_match`; site 01 | checked |
| 19 | −0.234 to −0.145 with white share; 38%; paper says "roughly 25%" | registry `t2c5_white_b`, `t2_drop_pct`; paper p. 557 | checked |
| 20 | 2012: −0.102; 2008: −0.018 | registry `t6c4_white_b`, `t6c3_white_b` (Table 6, p. 563) | checked |
| 21 | Republican president in 2008; punishing the party in power; 2012 challenger "less reactionary" | paper p. 554 ("when the Republican challenger is less reactionary (as was the case in 2012)"); p. 550 ("voters penalize Democratic incumbents … especially in 2016"); p. 562 | checked |
| 22 | The 100-voter county | site 07 (illustration, made-up numbers) | checked; labelled "picture" in the script |
| 23 | CCES, about 63,600 respondents, after the 2016 election, race and county recorded | registry `t3c1_n` 63,605; paper p. 556 | checked |
| 24 | Fullest survey model: −0.51, about half a percentage point | registry `t3c3_int_b`; site 08 | checked |
| 25 | Table note and authors' code cluster by county | paper p. 559, Table 3 note ("robust standard errors clustered by county"); site 08 (`individual_level.do`) | checked. Note: the same note also says "Robust standard errors in parentheses"; the script does not use this |
| 26 | Clustered 0.281 vs printed 0.257; printed = without clustering | registry `t3c3_int_se_grp`, `t3c3_int_se_pub`; `site.json` survey col. 3 `full.robust_dof.se` 0.2566 | checked (documented discrepancy D1) |
| 27 | p = 0.046 printed, 0.068 clustered | registry `t3c3_p_printed`, `t3c3_p_cluster` (normal distribution) | checked |
| 28 | The paper prints one star; by convention one star = 10% | `site.json` survey col. 3 `stars_published` "*" | checked, with a caveat: the paper's star legend under Tables 2–4 reads "*p < 0.01" (a misprint); the script says "by the usual convention" |
| 29 | The group does not know why and does not guess | site 08 | checked |
| 30 | Black respondents in hard-hit counties more likely to vote for Clinton than white respondents; replicates | registry `t4c1_black_int` 2.48; paper p. 559 | checked |
| 31 | ANES: gloomier about the national economy and getting ahead, not about own finances; authors: not a pocketbook issue | registry `t5c1_int`, `t5c3_int`, `t5c4_int` (n.s.); paper p. 561 ("no evidence that high layoffs operate strictly as a pocketbook economic issue") | checked |
| 32 | Racial voting gaps differ by state, e.g. regional history | site 09 (our motivation) | reasoning, not a finding; worded as a reason to check |
| 33 | One gap per state: 47 extra terms, within-state comparison | registry `ext_state_terms` (48 states in the sample minus California) | checked |
| 34 | −0.51 to −0.05 | registry `ext_base_b`, `ext_sw_b` | checked |
| 35 | 95% interval about −0.60 to +0.51, contains −0.51 | registry `ext_sw_lo` −0.603, `ext_sw_hi` 0.505 | checked |
| 36 | State terms can absorb a statewide effect; no effect found ≠ no effect | site 09; exam question 3c | checked (reasoning) |
| 37 | Survey evidence depends on standard errors and the between-state comparison | site 10 | checked |
| 38 | Three takeaways | sites 01, 04, 08–10 | checked |
| 39 | What would settle it | site 10 | checked |
| 40 | "most lost US manufacturing jobs are gone for good" | paper p. 564, conclusion | checked (three-word quote in the script) |

## Shortened version (3 Dec, evening)

The script was cut from about 1,890 to about 1,540 words so the parts still to voice fit the free
credits left this month. Sections 1–2 (part 1, already voiced) did not change. Claim numbers stay as
above; what changed:

- **No longer in the script:** 9 (average 6.3 layoffs per 100 workers), 10 (highest state averages),
  30 (Black respondents), 31 (second survey, outlook), 39 (what would settle it). All five stay on the
  website.
- **Shortened, re-checked against the same sources:**
  - 7–8: "divide by its workforce in an earlier year"; "the data come from the US Census Bureau and
    record the race of each laid-off worker" (paper p. 554; note 22; note 23 for non-Hispanic white).
  - 12: confounders now "such as age, education and racial make-up" (our framing, worded as "could").
  - 13: the instrument in one sentence, plus "the estimate then uses only the part of the layoffs that
    this prediction explains" (the standard reading of instrumental variables; site section 04).
  - 18: "Across all seven tables, 448 of 465 numbers match exactly" (registry `cmp_match`).
  - 19: "the estimate falls from minus 0.234 to minus 0.145" (same registry keys).
  - 21: now "the authors read this as voters punishing the party in power, most of all in 2016". Source:
    paper p. 550, "voters penalize Democratic incumbents more for white worker layoffs than for non-white
    layoffs, especially in 2016". The "less reactionary" quote (p. 554) is no longer used.
  - 22: the illustration is now a fall from fifty to forty-five Democratic votes; same point.
  - 29: the sentence about switching between both versions on the website was dropped.
  - 33: "47 extra terms" was dropped; "every state gets its own white–non-white gap" stays.
  - 36: the general line "not finding an effect isn't the same as showing there is none" was dropped;
    the wide interval (35) and the state-terms reasoning (36) stay.
  - 38: takeaway one now reads "the county results replicate exactly. Where white workers lost factory
    jobs, the Democrats lost more ground in 2016"; takeaway two names "the method's key assumption".
- **Checked mechanically:** `build_elevenlabs.py` rebuilt all parts (54 turns, every delivery cue
  matched once, no digit left in the spoken text), part 1 is byte-for-byte the voiced version
  (sha256 `82953ce6…`), and parts 2–7 come to 8,066 characters.

## Arithmetic re-done for this script

- 0.234: "just under a quarter" (0.25 would overstate by 7%).
- (0.234 − 0.145) / 0.234 = 0.380, so 38%.
- z = −0.513 / 0.2566 = −2.00, p = 0.046; z = −0.513 / 0.2812 = −1.82, p = 0.068 (two-sided, normal).
- 63,605 rounded to "about 63,600"; −0.603 and 0.505 rounded to −0.60 and 0.51.

## Open points for the group

1. Approve or rewrite the script before any more audio is made (credits). Part 1 is voiced; changing
   its text means voicing it again (1,723 credits), which the free credits left this month do not cover
   together with parts 2–7.
2. Pronunciation: Baccini is "ba-CHEE-nee". If the voice gets it wrong, the ElevenLabs version can
   spell it "Bacheeni" in that one line.
3. Course rules: PS4 encourages AI for the technical side and asks that nothing costs money.
   Generate on a free ElevenLabs plan only, credit ElevenLabs on the page if the plan requires it,
   and keep the AI-voice notice in the first minute and the full transcript on the page.
