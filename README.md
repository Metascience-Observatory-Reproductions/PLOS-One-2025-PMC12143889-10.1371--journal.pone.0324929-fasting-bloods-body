# Reproducing data in "Physiological and psychological responses to five-day fasting" with a random number generator

**Summary**

- All **1,680 cells** of the paper's S1 File ("Raw data used in analyses", sheet "Bloods and body": 40 columns, 42 rows of blood markers and body measures, before and after a 5-day fast) are reproduced at their printed precision by NumPy's legacy generator, `np.random.seed(42)`.
- The recipe takes every mean, SD and Cohen d it needs from the paper's own **Table 2**. Each column is one consecutive block of 42 normal draws, in sheet order.
- The paper presents the file as "Raw data used in analyses" from 42 women. It does not say the values were simulated or generated.
- Supporting observation: for 18 columns, the sheet's own mean and SD do not agree with Table 2, but the recipe's parameters are exactly Table 2's numbers. Table 2's tests and the Results text's changes cannot be recomputed from the sheet.

## Paper

Skurvydas A., Istomina N., Dadeliene R., Valanciene D., Hendrixson V., Giedrimas V., Mockiene A., Mialkowskyj D. L., Majauskiene D. "Physiological and psychological responses to five-day fasting." *PLOS One* 2025; 20(6): e0324929, published 6 June 2025. [doi:10.1371/journal.pone.0324929](https://doi.org/10.1371/journal.pone.0324929) · [Europe PMC](https://europepmc.org/article/PMC/PMC12143889).

## Dataset

The S1 File (`pone.0324929.s001.xlsx`) is captioned "Raw data used in analyses." Its one sheet, "Bloods and body", has 42 data rows and 40 columns: 20 analytes (blood markers, body composition, blood pressure), each "Before" and "After", printed to one decimal. `s1_bloods_and_body.csv` transcribes all of it; `table2.csv` transcribes Table 2.

What the paper says about these values:
- Methods, Participants: "The study was conducted from September 19–23, 2022, involving 42 healthy women with an average age of 49.8 years (± 9.3)."
- Methods, Procedures: "At the beginning and the end of the fasting period, the participants completed a questionnaire, and anthropometric measurements, and blood samples were taken."
- Table 2 caption: "The effects of a 5-day fast on blood indicators, body composition, and blood pressure before and after the fasting period."
- Data Availability: "All relevant data are within the paper and its Supporting Information files."
- Data analysis: "a paired samples t-test was performed, and Cohen’s d was calculated to determine the effect size", with "IBM SPSS Statistics (version 22; IBM Corp., Armonk, NY, USA)".

Nothing in the Methods, captions or Discussion says any value was simulated or random.

## Finding

```python
np.random.seed(42)
for _ in range(7): np.random.normal(size=42)        # 294 draws before the first column (see Not explained)
# then, for each of the 20 analytes in sheet order, a Before block and an After block of 42 draws:
z = np.random.normal(size=42)
standardised   = m + s * (z - z.mean()) / z.std()    # exactly mean m, SD s (divisor n)
raw            = np.random.normal(m, s, 42)          # = m + s * z
after_of_raw   = before_unrounded + shift + np.random.normal(size=42)   # shift = -d * sqrt((s_b**2 + s_a**2) / 2)
```

Every column is rounded to 1 decimal. `m`, `s` and `d` are the numbers printed in Table 2 (mean, SD, Cohen d). The 40 columns are blocks 0–39 of 42 draws, stream positions 294–1973.

- **Standardised columns: 924 of 924 cells** (22 columns). Leptin, leptin/adiponectin, IL-6, insulin, glucose, ketone body, waist, body mass, water mass, lean body mass and BEE, Before and After. Leptin After is the absolute value (three draws are negative); the other 21 columns are not folded.
- **Raw Before columns: 378 of 378 cells** (9 columns): adiponectin, BDNF, irisin, TNF-alpha, fat mass kg and %, BEE per kg, SBP, DBP. Table 2's Before mean and SD are the parameters of `normal(m, s)`.
- **After columns built from Before: 378 of 378 cells** (9 columns, the same analytes). After = unrounded Before + `shift` + one block of standard-normal draws (change SD 1). `shift` is the Cohen d printed in Table 2 times the pooled SD of the Before and After SDs, with the sign flipped. For each of the nine, the digits allow only a narrow interval of shifts (widths 0.0003–0.0083, `python replay.py --intervals`), and the Table 2-derived shift lies inside it. For fat mass (kg) it is −1.1119 to −1.1116, and the shift is −1.1117.
- **Derived columns.** None. Leptin/adiponectin is drawn like any other column; it is not the ratio of the leptin and adiponectin columns (observation 6).
- The two leptin/adiponectin columns (84 cells) hold only the values 0.0 to 0.3, so they carry little evidence on their own.

Run `python replay.py` (NumPy only); it writes `compare.csv` and exits non-zero on any mismatch. Last line:

    1680 of 1680 cells reproduced (40 columns x 42 rows, seed 42)

## Published vs generated values

First two and last data rows, five of the 20 analytes; `compare.csv` has all 40 columns (published, generated and diff for each).

<table>
<tr><th rowspan="2">row</th><th rowspan="2"></th><th colspan="2">Leptin, ng/mL</th><th colspan="2">Adiponectin, µg/mL</th><th colspan="2">Ketone body, mmol/l</th><th colspan="2">Body mass, kg</th><th colspan="2">SBP, mm/Hg</th></tr>
<tr><th>Before</th><th>After</th><th>Before</th><th>After</th><th>Before</th><th>After</th><th>Before</th><th>After</th><th>Before</th><th>After</th></tr>
<tr><td>2</td><td>published</td><td>4.6</td><td>0.1</td><td>54.0</td><td>58.3</td><td>0.5</td><td>5.6</td><td>80.3</td><td>89.5</td><td>127.9</td><td>129.0</td></tr>
<tr><td></td><td>generated</td><td>4.6</td><td>0.1</td><td>54.0</td><td>58.3</td><td>0.5</td><td>5.6</td><td>80.3</td><td>89.5</td><td>127.9</td><td>129.0</td></tr>
<tr><td>3</td><td>published</td><td>1.5</td><td>0.9</td><td>28.5</td><td>32.5</td><td>1.1</td><td>5.0</td><td>108.1</td><td>84.7</td><td>130.0</td><td>130.5</td></tr>
<tr><td></td><td>generated</td><td>1.5</td><td>0.9</td><td>28.5</td><td>32.5</td><td>1.1</td><td>5.0</td><td>108.1</td><td>84.7</td><td>130.0</td><td>130.5</td></tr>
<tr><td>43</td><td>published</td><td>3.1</td><td>1.8</td><td>36.0</td><td>38.2</td><td>0.8</td><td>5.3</td><td>87.5</td><td>93.9</td><td>118.4</td><td>118.5</td></tr>
<tr><td></td><td>generated</td><td>3.1</td><td>1.8</td><td>36.0</td><td>38.2</td><td>0.8</td><td>5.3</td><td>87.5</td><td>93.9</td><td>118.4</td><td>118.5</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 2 reports the recipe's parameters for 18 columns the sheet does not match.** Comparing the sheet's own column statistics with Table 2 (within one printed digit), the mean and SD agree for 20 of 40 columns. All 20 are standardised columns, which have Table 2's mean and SD by construction. The other 20 are the 18 raw or built-from-Before columns, plus leptin After and leptin/adiponectin After. For example, adiponectin Before is 35.4 ± 8.9 in the sheet and 35.4 ± 8.5 in Table 2, which is the recipe's parameter; SBP Before is 125 ± 6.9 against 125.7 ± 8.4.
2. **The standardised columns match Table 2's SD with divisor n.** Across the 40 columns the SD agrees with divisor n in 22 and with divisor n−1 in 11.
3. **Table 2's other columns do not follow from the sheet.** The sheet's per-row After/before % agrees with Table 2 (mean and SD) for 0 of 20 analytes. Body mass is 96.3 ± 15.9 in the sheet against 95.2 ± 0.82 in the table. A paired t-test on the sheet agrees with Table 2's p-value for 7 of 20; for body mass it gives p = 0.0465 (table: 0.0001), for lean body mass 0.066 and for BEE 0.179 (table: 0.0001 for both).
4. **The Results text's changes do not follow from the sheet.** The text says "the body mass decreased by 4.25 ± 0.76 kg (4.8 ± 0.8%) (p < 0.0001)". Taking rows as the same person, the sheet gives 4.31 ± 13.61 kg; 13 of 42 rows are heavier after the fast, with changes from −26.9 to +35.5 kg. Lean body mass, waist and BEE are higher after in 19, 14 and 18 of 42 rows. The sheet has no participant ID.
5. **Identities between columns fail.** Fat mass % equals 100 × fat mass kg / body mass (±0.5) in 3 of 42 Before rows and 1 of 42 After rows. BEE per kg equals BEE / body mass (±0.1) in 1 of 42 rows in each set.
6. **Leptin/adiponectin is not the ratio of its two columns.** It equals round(leptin / adiponectin, 1) in 16 of 42 Before rows and 27 of 42 After rows.
7. **Table 3's correlations do not follow from the sheet.** With 100 × After/Before for fat mass and lean body mass, the sheet gives r = +0.48 with baseline adiponectin for fat (Table 3: −0.75) and −0.17 for lean mass (0.79). The text's r = 0.94 between the decreases in lean mass and BEE is −0.07 in the sheet, and r = −0.93 for fat mass and BEE is 0.19.
8. **Signs and bounds.** Ketone body Before has two negative values (−0.7, −0.1). One leptin Before value (0.0) is below the stated assay sensitivity of 0.05 ng/mL. No value has more than one decimal.

## Not explained

- **The first 294 draws.** The first column starts at stream position 294 = 7 × 42. Seven earlier blocks of 42 draws were consumed by something that is not in S1 (for example other variables of the same 42 participants). Nothing here identifies them.
- **Two code paths.** Why nine analytes use a raw Before plus a built-from-Before After, and eleven use standardised draws, is not explained.
- **Variables outside S1.** Table 1, WHR, DWF, mood scores and Table 3's psychological columns are not in S1 and could not be tested.
- **Table 2 against the sheet.** Observations 1 to 7 show Table 2, Table 3 and the text do not follow from the sheet. They do not show which came first or how.

## Open checks

- Whether an earlier version of these data exists (a thesis, preprint or conference paper by the same authors) was not searched for.
- Table 2 prints the BDNF After SD as "6,4" (decimal comma); the recipe reads it as 6.4.

## Technical notes

- The stream is `numpy_legacy` standard normals. Every block starts at an even position, so consecutive `np.random.normal(size=42)` calls equal consecutive slices of `standard_normal`, which is how `replay.py` takes them.
- A fit of `a + b * z` to a standardised column finds `a = m − s·mean(z)/std(z)`, `b = s/std(z)`. The generator-details section below lists them that way, for example Leptin Before as `3.53 + 2.88 * z`, which is Table 2's 4.22 ± 2.1 standardised. `python replay.py --affine` prints each one.
- Cells are compared as `round(generated, 1) == published`; `compare.csv` keeps the exact generated value.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0324929.s001.xlsx [Bloods and body], column 'Leptin, ng/mL Before' | `np.random.seed(42)`, then `np.random.normal(3.53, 2.88, 336)` | — | 294–335 | 42 of 42 |
| F1B2 | pone.0324929.s001.xlsx [Bloods and body], column 'Adiponectin, µg/mL Before' | `np.random.seed(42)`, then `np.random.normal(35.4, 8.5, 420)` | — | 378–419 | 42 of 42 |
| F1B3 | pone.0324929.s001.xlsx [Bloods and body], column 'BDNF, ng/mL Before' | `np.random.seed(42)`, then `np.random.normal(22.7, 7.5, 588)` | — | 546–587 | 42 of 42 |
| F1B4 | pone.0324929.s001.xlsx [Bloods and body], column 'Irisin, ng/mL Before' | `np.random.seed(42)`, then `np.random.normal(8.4, 2.5, 672)` | — | 630–671 | 42 of 42 |
| F1B5 | pone.0324929.s001.xlsx [Bloods and body], column 'TNF-alpha, pg/mL Before' | `np.random.seed(42)`, then `np.random.normal(31.5, 14.1, 756)` | — | 714–755 | 42 of 42 |
| F1B6 | pone.0324929.s001.xlsx [Bloods and body], column 'IL-6, pg/mL Before' | `np.random.seed(42)`, then `np.random.normal(1.53, 0.51, 840)` | — | 798–839 | 42 of 42 |
| F1B7 | pone.0324929.s001.xlsx [Bloods and body], column 'IL-6, pg/mL After' | `np.random.seed(42)`, then `np.random.normal(2.1632, 0.7725, 882)` | — | 840–881 | 42 of 42 |
| F1B8 | pone.0324929.s001.xlsx [Bloods and body], column 'Insulin, µIU/mL Before' | `np.random.seed(42)`, then `np.random.normal(4.395, 1.449, 924)` | — | 882–923 | 42 of 42 |
| F1B9 | pone.0324929.s001.xlsx [Bloods and body], column 'Insulin, µIU/mL After' | `np.random.seed(42)`, then `np.random.normal(1.56, 0.48, 966)` | — | 924–965 | 42 of 42 |
| F1B10 | pone.0324929.s001.xlsx [Bloods and body], column 'Glucose, mmol/l Before' | `np.random.seed(42)`, then `np.random.normal(5.287, 1.206, 1008)` | — | 966–1007 | 42 of 42 |
| F1B11 | pone.0324929.s001.xlsx [Bloods and body], column 'Glucose, mmol/l After' | `np.random.seed(42)`, then `np.random.normal(3.545, 0.544, 1050)` | — | 1008–1049 | 42 of 42 |
| F1B12 | pone.0324929.s001.xlsx [Bloods and body], column 'Ketone body, mmol/l Before' | `np.random.seed(42)`, then `np.random.normal(0.84, 0.55, 1092)` | — | 1050–1091 | 42 of 42 |
| F1B13 | pone.0324929.s001.xlsx [Bloods and body], column 'Ketone body, mmol/l After' | `np.random.seed(42)`, then `np.random.normal(4.95, 0.88, 1134)` | — | 1092–1133 | 42 of 42 |
| F1B14 | pone.0324929.s001.xlsx [Bloods and body], column 'Waist circumference, cm Before' | `np.random.seed(42)`, then `np.random.normal(95.324, 7.189, 1176)` | — | 1134–1175 | 42 of 42 |
| F1B15 | pone.0324929.s001.xlsx [Bloods and body], column 'Waist circumference, cm After' | `np.random.seed(42)`, then `np.random.normal(91.434, 8.072, 1218)` | — | 1176–1217 | 42 of 42 |
| F1B16 | pone.0324929.s001.xlsx [Bloods and body], column 'Body mass, kg Before' | `np.random.seed(42)`, then `np.random.normal(88.068, 9.345, 1260)` | — | 1218–1259 | 42 of 42 |
| F1B17 | pone.0324929.s001.xlsx [Bloods and body], column 'Body mass, kg After' | `np.random.seed(42)`, then `np.random.normal(83.9, 10.046, 1302)` | — | 1260–1301 | 42 of 42 |
| F1B18 | pone.0324929.s001.xlsx [Bloods and body], column 'Fat mass, kg Before' | `np.random.seed(42)`, then `np.random.normal(32.6, 8.7, 1344)` | — | 1302–1343 | 42 of 42 |
| F1B19 | pone.0324929.s001.xlsx [Bloods and body], column 'Water mass, kg Before' | `np.random.seed(42)`, then `np.random.normal(39.172, 6.836, 1428)` | — | 1386–1427 | 42 of 42 |
| F1B20 | pone.0324929.s001.xlsx [Bloods and body], column 'Water mass, kg After' | `np.random.seed(42)`, then `np.random.normal(36.59, 6.14, 1470)` | — | 1428–1469 | 42 of 42 |
| F1B21 | pone.0324929.s001.xlsx [Bloods and body], column 'Lean body mass, kg Before' | `np.random.seed(42)`, then `np.random.normal(54.5, 8, 1512)` | — | 1470–1511 | 42 of 42 |
| F1B22 | pone.0324929.s001.xlsx [Bloods and body], column 'Lean body mass, kg After' | `np.random.seed(42)`, then `np.random.normal(53.43, 6.5, 1554)` | — | 1512–1553 | 42 of 42 |
| F1B23 | pone.0324929.s001.xlsx [Bloods and body], column 'Fat mass, % Before' | `np.random.seed(42)`, then `np.random.normal(36.2, 5.4, 1596)` | — | 1554–1595 | 42 of 42 |
| F1B24 | pone.0324929.s001.xlsx [Bloods and body], column 'BEE, kcal/day Before' | `np.random.seed(42)`, then `np.random.normal(1281.838, 150.118, 1680)` | — | 1638–1679 | 42 of 42 |
| F1B25 | pone.0324929.s001.xlsx [Bloods and body], column 'BEE, kcal/day After' | `np.random.seed(42)`, then `np.random.normal(1273.125, 127.823, 1722)` | — | 1680–1721 | 42 of 42 |
| F1B26 | pone.0324929.s001.xlsx [Bloods and body], column 'BEE, kcal, kg/day Before' | `np.random.seed(42)`, then `np.random.normal(15.1, 1.1, 1764)` | — | 1722–1763 | 42 of 42 |
| F1B27 | pone.0324929.s001.xlsx [Bloods and body], column 'SBP, mm/Hg Before' | `np.random.seed(42)`, then `np.random.normal(125.7, 8.4, 1848)` | — | 1806–1847 | 42 of 42 |
| F1B28 | pone.0324929.s001.xlsx [Bloods and body], column 'DBP, mm/Hg before' | `np.random.seed(42)`, then `np.random.normal(79.4, 7.1, 1932)` | — | 1890–1931 | 42 of 42 |
| F1B29 | pone.0324929.s001.xlsx [Bloods and body], column 'Leptin, ng/mL After' | `np.random.seed(42)`, then `np.random.normal(1.46, 1.67, 378)` | — | 356–377 | 22 of 22 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the recipe, checks, what is not explained, status |
| `s1_bloods_and_body.csv` | the S1 File's sheet "Bloods and body", transcribed (42 rows, 40 columns, plus the sheet row) |
| `table2.csv` | the paper's Table 2, transcribed as printed |
| `replay.py` | regenerates all 1,680 cells with NumPy and compares each; exits non-zero on any mismatch |
| `checks.py` | consistency checks between the sheet, Table 2, Table 3 and the Results text |
| `compare.csv` | published, generated (exact) and diff (published − generated) for every cell, written by `replay.py` |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the S1 workbook and the article XML for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding Statement). "The author(s) received no specific funding for this work."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
