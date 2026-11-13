"""Consistency checks between the S1 File ("Bloods and body") and the paper's own text and tables.
No generator is used here; every number is recomputed from s1_bloods_and_body.csv and table2.csv.

1. Table 2 means and SDs vs the sheet's own columns.
2. Table 2 SD convention (population SD, ddof=0, or sample SD, ddof=1).
3. Table 2 "After/before %", p-values and Cohen d vs the sheet.
4. Numbers quoted in the Results text vs the sheet.
5. Row-wise changes (the sheet has no participant ID; rows are taken as the same person).
6. Identities that must hold between columns (fat %, fat kg and body mass; BEE per kg).
7. Table 3 correlations vs the sheet.
8. Leptin/adiponectin vs the two columns it should be the ratio of.
9. Negative values and the assay sensitivities the Methods state.

Run:  python checks.py      (numpy and scipy)
"""

import csv
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.dont_write_bytecode = True      # keep the repo free of __pycache__
from replay import ANALYTES, num, read_published, read_table2

HERE = Path(__file__).resolve().parent
T2 = read_table2()
with open(HERE / "table2.csv", encoding="utf-8", newline="") as f:
    T2_TEXT = {r["analyte"]: r for r in csv.DictReader(f)}
COLS, _, P = read_published()


def col(analyte, side):
    return P["DBP, mm/Hg before" if (analyte, side) == ("DBP, mm/Hg", "Before") else f"{analyte} {side}"]


def decimals(text):
    t = text.replace(",", ".")
    return len(t.split(".")[1]) if "." in t else 0


def close(value, printed_text, units=1):
    """within `units` x the last printed digit (the sheet's own values are rounded to 1 decimal,
    so its recomputed means and SDs carry a small rounding error of their own)"""
    return abs(float(value) - num(printed_text)) <= units * 10.0 ** -decimals(printed_text) + 1e-9


def r(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def pct_ratio(a, b):
    return a / b * 100


rows = [(sn, tn, kb, ka) for sn, tn, kb, ka in ANALYTES]

# ---------------------------------------------------------------- 1 and 2
print("1. Table 2 mean and SD vs the sheet's columns (sheet statistic within 1 unit of the last printed digit)")
n_cols = n_mean = n_sd0 = n_sd1 = n_both0 = 0
misses = []
for sn, tn, kb, ka in rows:
    for side, kind, mk, sk in (("Before", kb, "before_average", "before_sd"), ("After", ka, "after_average", "after_sd")):
        x = col(sn, side)
        txt = T2_TEXT[tn]
        m_ok = close(x.mean(), txt[mk])
        s0 = close(x.std(ddof=0), txt[sk])
        s1 = close(x.std(ddof=1), txt[sk])
        n_cols += 1
        n_mean += m_ok
        n_sd0 += s0
        n_sd1 += s1
        n_both0 += m_ok and s0
        if not (m_ok and s0):
            misses.append(f"{sn} {side} (sheet {x.mean():.3g} / {x.std(ddof=0):.3g}, Table 2 {txt[mk]} / {txt[sk]})")
print(f"   {n_cols} columns: mean agrees in {n_mean}; SD agrees (ddof=0) in {n_sd0}, (ddof=1) in {n_sd1}; both mean and SD in {n_both0}")
print(f"   columns where the mean or SD does not agree ({len(misses)}), sheet mean / SD against Table 2 mean / SD:")
for m in misses:
    print("     -", m)

print("\n2. Table 2 After/before %, p and Cohen d vs the sheet (rows paired in sheet order)")
print(f"   {'analyte':26s} {'ratio mean/SD (sheet)':>22s} {'(Table 2)':>12s} {'p (sheet)':>11s} {'(T2)':>7s} {'d (sheet)':>10s} {'(T2)':>6s}")
n_p_ok = n_d_ok = n_ratio_ok = 0
for sn, tn, kb, ka in rows:
    b, a = col(sn, "Before"), col(sn, "After")
    ok = (b > 0).all() and (a > 0).all()
    ratio = pct_ratio(a, b) if ok else None
    p = stats.ttest_rel(b, a).pvalue
    d = (b.mean() - a.mean()) / np.sqrt((b.std() ** 2 + a.std() ** 2) / 2)
    t = T2_TEXT[tn]
    pt = num(t["p_value"])
    dt = num(t["cohen_d"])
    p_ok = (p < 0.0001 and pt <= 0.0001) or abs(p - pt) <= 0.0005 + 0.05 * pt
    n_p_ok += p_ok
    n_d_ok += abs(d - dt) <= 0.05
    rs = f"{ratio.mean():.1f}/{ratio.std(ddof=1):.1f}" if ok else "n/a (zero)"
    if ok:
        n_ratio_ok += close(ratio.mean(), t["after_over_before_pct_average"]) and close(ratio.std(ddof=1), t["after_over_before_pct_sd"])
    ps = "<0.0001" if p < 0.0001 else f"{p:.4f}"
    print(f"   {sn:26s} {rs:>22s} {t['after_over_before_pct_average'] + '/' + t['after_over_before_pct_sd']:>12s} {ps:>11s} {t['p_value']:>7s} {d:>10.2f} {t['cohen_d']:>6s}")
print(f"   Table 2 After/before % (mean and SD) within 1 unit of the sheet's: {n_ratio_ok} of {len(rows)} analytes")
print(f"   Table 2 p-value agrees with a paired t-test on the sheet (both < 0.0001, or within 5%): {n_p_ok} of {len(rows)}")
print(f"   Table 2 Cohen d within 0.05 of (mean difference / pooled SD) from the sheet: {n_d_ok} of {len(rows)}")

# ---------------------------------------------------------------- 4
print("\n3. Numbers quoted in the Results text vs the sheet (mean ± SD of the row-wise decrease, in the column's units)")
quotes = [
    ("Body mass, kg", "body mass decreased by 4.25 ± 0.76 kg (4.8 ± 0.8%)"),
    ("Fat mass, kg", "fat mass decreased by 1.07 ± 1.5 kg (3.7 ± 3.1%)"),
    ("Lean body mass, kg", "LBM decreased by 3.18 ± 1.7 kg (5.4 ± 1.8%)"),
    ("Waist circumference, cm", "waist circumference decreased by 6.6 ± 5.5 cm (6.34 ± 4.2%)"),
    ("BEE, kcal/day", "BEE decreased by 2.5 ± 1.2%"),
]
for sn, quote in quotes:
    b, a = col(sn, "Before"), col(sn, "After")
    dd, pc = b - a, (b - a) / b * 100
    print(f"   {quote}")
    print(f"      sheet: {dd.mean():.2f} ± {dd.std(ddof=1):.2f} ({pc.mean():.2f} ± {pc.std(ddof=1):.2f}%)")

# ---------------------------------------------------------------- 5
print("\n4. Row-wise change in body mass over the 5-day fast (rows paired in sheet order)")
bm_b, bm_a = col("Body mass, kg", "Before"), col("Body mass, kg", "After")
ch = bm_a - bm_b
print(f"   rows with a higher body mass after fasting: {(ch > 0).sum()} of {len(ch)}")
print(f"   change ranges from {ch.min():+.1f} kg to {ch.max():+.1f} kg; SD of the change {ch.std(ddof=1):.2f} kg (text: 0.76 kg)")
print(f"   paired t-test on the sheet: p = {stats.ttest_rel(bm_b, bm_a).pvalue:.4f} (Table 2: p = {T2_TEXT['Body mass, kg']['p_value']})")
for sn in ("Lean body mass, kg", "Waist circumference, cm", "BEE, kcal/day"):
    b, a = col(sn, "Before"), col(sn, "After")
    print(f"   {sn}: higher after fasting in {(a > b).sum()} of {len(b)} rows")

# ---------------------------------------------------------------- 6
print("\n5. Identities between columns (all rows)")
for side in ("Before", "After"):
    bm, fk, lb = col("Body mass, kg", side), col("Fat mass, kg", side), col("Lean body mass, kg", side)
    fp, bee, beekg = col("Fat mass, %", side), col("BEE, kcal/day", side), col("BEE, kcal, kg/day", side)
    n1 = int((np.abs(fp - 100 * fk / bm) <= 0.5).sum())
    n2 = int((np.abs(beekg - bee / bm) <= 0.1).sum())
    n3 = int((np.abs(fk + lb - bm) <= 1.0).sum())
    print(f"   {side}: Fat mass % = 100 x Fat mass kg / Body mass within 0.5 points in {n1} of 42 rows; "
          f"BEE kcal/kg/day = BEE / Body mass within 0.1 in {n2} of 42; "
          f"Fat + Lean within 1 kg of Body mass in {n3} of 42")
    print(f"           Fat + Lean - Body mass ranges {np.min(fk + lb - bm):+.1f} to {np.max(fk + lb - bm):+.1f} kg")

# ---------------------------------------------------------------- 7
print("\n6. Table 3 correlations (n = 42) vs the sheet")
t3_cols = [("Adiponectin, µg/mL", -0.75, 0.79), ("BDNF, ng/mL", -0.37, 0.41), ("Irisin, ng/mL", -0.12, 0.09),
           ("Leptin, ng/mL", -0.05, 0.11), ("Insulin, µIU/mL", -0.12, 0.45), ("TNF-alpha, pg/mL", -0.15, -0.22)]
fat_ratio = pct_ratio(col("Fat mass, kg", "After"), col("Fat mass, kg", "Before"))
lbm_ratio = pct_ratio(col("Lean body mass, kg", "After"), col("Lean body mass, kg", "Before"))
print(f"   {'baseline marker':20s} {'Fat after/before %':>26s} {'LBM after/before %':>26s}")
print(f"   {'':20s} {'Table 3':>12s} {'sheet':>13s} {'Table 3':>12s} {'sheet':>13s}")
for name, tf, tl in t3_cols:
    x = col(name, "Before")
    print(f"   {name:20s} {tf:>12.2f} {r(x, fat_ratio):>13.2f} {tl:>12.2f} {r(x, lbm_ratio):>13.2f}")
d_lbm = col("Lean body mass, kg", "Before") - col("Lean body mass, kg", "After")
d_fat = col("Fat mass, kg", "Before") - col("Fat mass, kg", "After")
d_bee = col("BEE, kcal/day", "Before") - col("BEE, kcal/day", "After")
print(f"   decrease in LBM vs decrease in BEE: text r = 0.94, sheet r = {r(d_lbm, d_bee):.2f}")
print(f"   decrease in fat mass vs decrease in BEE: text r = -0.93, sheet r = {r(d_fat, d_bee):.2f}")

# ---------------------------------------------------------------- 8
print("\n7. Leptin/adiponectin vs the ratio of the Leptin and Adiponectin columns")
for side in ("Before", "After"):
    la, le, ad = col("Leptin/adiponectin", side), col("Leptin, ng/mL", side), col("Adiponectin, µg/mL", side)
    n_eq = int((np.abs(np.round(le / ad, 1) - la) < 1e-9).sum())
    print(f"   {side}: column equals round(Leptin / Adiponectin, 1) in {n_eq} of 42 rows; "
          f"distinct values in the column: {sorted(set(la.tolist()))}")

# ---------------------------------------------------------------- 9
print("\n8. Negative values and the assay sensitivities stated in the Methods")
for c in COLS:
    neg = P[c][P[c] < 0]
    if len(neg):
        print(f"   {c}: {len(neg)} negative values ({', '.join(f'{v:g}' for v in neg)})")
sens = {"Leptin, ng/mL": 0.05, "Adiponectin, µg/mL": 0.5, "TNF-alpha, pg/mL": 0.1, "BDNF, ng/mL": 0.005,
        "Irisin, ng/mL": 0.1, "IL-6, pg/mL": 0.1, "Insulin, µIU/mL": 0.1}
below = {f"{k} {s}": int((col(k, s) < v).sum()) for k, v in sens.items() for s in ("Before", "After")}
print(f"   ELISA analyte cells below the stated assay sensitivity: {sum(below.values())} of {2 * 42 * len(sens)}"
      + ("" if not sum(below.values()) else f" ({', '.join(k + ': ' + str(n) for k, n in below.items() if n)})"))
print(f"   cells with more than one decimal anywhere in the sheet: "
      f"{sum(int((np.round(P[c], 1) != P[c]).sum()) for c in COLS)} of {len(COLS) * 42}")
