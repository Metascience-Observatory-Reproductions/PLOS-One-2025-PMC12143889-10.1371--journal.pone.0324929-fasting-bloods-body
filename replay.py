"""Regenerate the S1 File ("Bloods and body") of PMC12143889 from np.random.seed(42).

Paper: "Physiological and psychological responses to five-day fasting", PLOS One 2025, e0324929.
https://doi.org/10.1371/journal.pone.0324929

The supplementary sheet (pone.0324929.s001.xlsx, transcribed in s1_bloods_and_body.csv) has 40
columns x 42 rows: 20 analytes, each "Before" and "After". The paper's Table 2 (table2.csv) gives
a mean and SD for each. This script regenerates every cell from one NumPy stream:

  np.random.seed(42); 294 draws (7 x 42) are consumed first, then the 40 columns take one
  consecutive block of 42 standard-normal draws each, in sheet order (block k = column k).

Each block z (42 values) becomes a column in one of three ways (m, s = Table 2 mean and SD):
  std    m + s * (z - mean(z)) / std(z)        z standardised (np.std, ddof=0): the column has
                                               exactly mean m and SD s (np.std, ddof=0)
  raw    m + s * z                             np.random.normal(m, s, 42)
  delta  Before(raw, unrounded) + shift + z    shift = -d * sqrt((s_before^2 + s_after^2) / 2)
                                               with d the Table 2 Cohen d; the change has SD 1
Leptin After additionally takes the absolute value (three draws are negative). All columns are
rounded to 1 decimal. Nothing from the paper beyond Table 2's printed numbers is used.

Run:  python replay.py          (needs only numpy; exits non-zero if any cell fails to reproduce)
      python replay.py --affine     also prints each std column as a + b * z (the form a fit finds)
      python replay.py --intervals  also prints, for each delta column, the interval of constant
                                    shifts the published digits allow, and the shift used
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, N, SKIP = 42, 42, 7 * 42          # 7 x 42 = 294 draws come before the first column

# analyte (as the sheet names it), Table 2 row label, how Before / After are built
ANALYTES = [
    ("Leptin, ng/mL",             "Leptin, ng/mL",           "std",   "std_abs"),
    ("Adiponectin, µg/mL",        "Adiponectin, µg/mL",      "raw",   "delta"),
    ("Leptin/adiponectin",        "Leptin/adiponectin",      "std",   "std"),
    ("BDNF, ng/mL",               "BDNF, ng/mL",             "raw",   "delta"),
    ("Irisin, ng/mL",             "Irisin, ng/mL",           "raw",   "delta"),
    ("TNF-alpha, pg/mL",          "TNF-alpha, pg/mL",        "raw",   "delta"),
    ("IL-6, pg/mL",               "IL-6, pg/mL",             "std",   "std"),
    ("Insulin, µIU/mL",           "Insulin, µIU/mL)",        "std",   "std"),   # ")" is in Table 2
    ("Glucose, mmol/l",           "Glucose, mmol/l",         "std",   "std"),
    ("Ketone body, mmol/l",       "Ketone body, mmol/l",     "std",   "std"),
    ("Waist circumference, cm",   "Waist circumference, cm", "std",   "std"),
    ("Body mass, kg",             "Body mass, kg",           "std",   "std"),
    ("Fat mass, kg",              "Fat mass, kg",            "raw",   "delta"),
    ("Water mass, kg",            "Water mass, kg",          "std",   "std"),
    ("Lean body mass, kg",        "Lean body mass, kg",      "std",   "std"),
    ("Fat mass, %",               "Fat mass, %",             "raw",   "delta"),
    ("BEE, kcal/day",             "BEE, kcal/day",           "std",   "std"),
    ("BEE, kcal, kg/day",         "BEE, kcal, kg/day",       "raw",   "delta"),
    ("SBP, mm/Hg",                "SBP, mm/Hg",              "raw",   "delta"),
    ("DBP, mm/Hg",                "DBP, mm/Hg",              "raw",   "delta"),
]


def num(text):
    """Parse a number as printed in Table 2 (U+2212 minus, one decimal comma in '6,4')."""
    return float(text.replace("−", "-").replace(",", "."))


def read_table2():
    with open(HERE / "table2.csv", encoding="utf-8", newline="") as f:
        return {r["analyte"]: {k: num(v) for k, v in r.items() if k != "analyte"} for r in csv.DictReader(f)}


def read_published():
    with open(HERE / "s1_bloods_and_body.csv", encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        rows = list(rd)
        return rd.fieldnames[1:], [r["sheet_row"] for r in rows], {c: np.array([float(r[c]) for r in rows]) for c in rd.fieldnames[1:]}


def generate(table2):
    """Return {sheet column name: (exact generated values, kind, block start, parameters)}."""
    rs = np.random.RandomState(SEED)
    stream = rs.standard_normal(SKIP + 40 * N)       # == np.random.seed(42) then 47 calls normal(size=42)
    out, k = {}, 0
    for sheet_name, t2name, kind_b, kind_a in ANALYTES:
        t = table2[t2name]
        before_unrounded = None
        for side, kind in (("Before", kind_b), ("After", kind_a)):
            start = SKIP + k * N
            z = stream[start:start + N]
            if side == "Before":
                m, s = t["before_average"], t["before_sd"]
            else:
                m, s = t["after_average"], t["after_sd"]
            if kind in ("std", "std_abs"):
                v = m + s * (z - z.mean()) / z.std()
                if kind == "std_abs":
                    v = np.abs(v)
                par = (m, s)
            elif kind == "raw":
                v = m + s * z
                before_unrounded = v
                par = (m, s)
            else:                                     # delta
                pooled = np.sqrt((t["before_sd"] ** 2 + t["after_sd"] ** 2) / 2)
                shift = -t["cohen_d"] * pooled
                v = before_unrounded + shift + z
                par = (shift, 1.0)
            name = f"{sheet_name} {side}"
            if sheet_name == "DBP, mm/Hg" and side == "Before":
                name = "DBP, mm/Hg before"           # the sheet's own capitalisation
            out[name] = (v, kind, start, par)
            k += 1
    return out


def main():
    table2 = read_table2()
    columns, rowids, published = read_published()
    gen = generate(table2)
    assert list(gen) == columns, "column order differs from the sheet"

    cmp_cols, header = [], ["sheet_row"]
    per_kind, bad = {}, []
    for c in columns:
        v, kind, start, par = gen[c]
        pub = published[c]
        ok = np.round(v, 1) == pub                      # -0.0 == 0.0 is True
        n_ok = int(ok.sum())
        a, b = per_kind.get(kind, (0, 0))
        per_kind[kind] = (a + n_ok, b + N)
        if n_ok != N:
            bad.append((c, N - n_ok))
        header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
        cmp_cols.append((pub, v))

    with open(HERE / "compare.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for i in range(N):
            row = [rowids[i]]
            for pub, v in cmp_cols:
                d = pub[i] - v[i]
                row += [repr(float(pub[i])), repr(float(v[i])), "0" if d == 0 else f"{d:.2e}"]
            w.writerow(row)

    if "--affine" in sys.argv:
        rs = np.random.RandomState(SEED).standard_normal(SKIP + 40 * N)
        print("std columns written as a + b * z (z = the raw 42-draw block):")
        for c in columns:
            v, kind, start, par = gen[c]
            if kind in ("std", "std_abs"):
                z = rs[start:start + N]
                m, s = par
                print(f"  {c:34s} stream {start}-{start + N - 1}  a = {m - s * z.mean() / z.std():.3f}  b = {s / z.std():.3f}")

    if "--intervals" in sys.argv:
        zs = np.random.RandomState(SEED).standard_normal(SKIP + 40 * N)
        print("delta columns: shift interval allowed by the published digits (change SD fixed at 1) vs shift used:")
        for i, c in enumerate(columns):
            v, kind, start, par = gen[c]
            if kind == "delta":
                before = gen[columns[i - 1]][0]
                resid = published[c] - before - zs[start:start + N]
                lo, hi = float(np.max(resid - 0.05)), float(np.min(resid + 0.05))
                print(f"  {c:34s} allowed [{lo:.4f}, {hi:.4f}]  used {par[0]:.4f}  {'inside' if lo <= par[0] <= hi else 'OUTSIDE'}")

    labels = {"std": "standardised normal draws", "std_abs": "standardised normal draws, absolute value",
              "raw": "normal(mean, SD) draws", "delta": "Before + change draws"}
    for kind in ("std", "std_abs", "raw", "delta"):
        a, b = per_kind[kind]
        print(f"{labels[kind]:44s} {a} of {b} cells reproduced")
    for c, n in bad:
        print(f"MISMATCH {c}: {n} of {N} cells differ")
    tot_ok = sum(a for a, _ in per_kind.values())
    tot = sum(b for _, b in per_kind.values())
    print(f"{tot_ok} of {tot} cells reproduced ({len(columns)} columns x {N} rows, seed {SEED})")
    return 0 if tot_ok == tot else 1


if __name__ == "__main__":
    sys.exit(main())
