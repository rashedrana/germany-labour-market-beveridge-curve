#!/usr/bin/env python3
"""Full analysis for the Germany labour-market / Beveridge-curve paper (#05).

Every number printed in the paper comes out of this script, computed from
the Eurostat CSVs in ../data (downloaded with src/download_data.py).
Outputs: analysis_results.json + figures/*.png (300 dpi) + labour.db
(SQLite, built from the same CSVs; the documented queries live in
../sql/queries.sql and are executed here so the SQL reproduces the
headline numbers).
"""
import json
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.expanduser("~/workspace/germany-labour-market-beveridge-curve")
DATA = os.path.join(ROOT, "data")
PAPER = os.path.join(ROOT, "paper")
FIG = os.path.join(PAPER, "figures")
os.makedirs(FIG, exist_ok=True)
R = {}

plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 100,
    "savefig.dpi": 300, "axes.spines.top": False, "axes.spines.right": False,
})
C_DE, C_UR, C_EU, C_ALT = "#1f4e79", "#c0392b", "#2e86ab", "#e67e22"
GEOS = ["DE", "FR", "IT", "ES", "NL", "PL", "EU27_2020"]
GEO_LBL = {"DE": "Germany", "FR": "France", "IT": "Italy", "ES": "Spain",
           "NL": "Netherlands", "PL": "Poland", "EU27_2020": "EU27"}


def load(f):
    return pd.read_csv(os.path.join(DATA, f))


# ---------------------------------------------------------------- load data
jvr_a = load("eurostat_jvs_a_rate_r2.csv")          # annual vacancy rate
jvr_q = load("eurostat_jvs_q_nace2_de.csv")         # quarterly vacancies, DE
ur_a = load("eurostat_une_rt_a.csv")                # annual unemployment rate
ur_q = load("eurostat_une_rt_q.csv")                # quarterly unemployment rate
emp = load("eurostat_lfsi_emp_a.csv")               # employment / labour force
ltu = load("eurostat_une_ltu_a.csv")               # long-term unemployment

R["coverage"] = {
    "jvr_annual": [str(jvr_a.time.min()), str(jvr_a.time.max())],
    "ur_annual": [str(ur_a.time.min()), str(ur_a.time.max())],
    "jvr_quarterly_de": [str(jvr_q.time.min()), str(jvr_q.time.max())],
    "ur_quarterly": [str(ur_q.time.min()), str(ur_q.time.max())],
    "downloaded": "2026-12-02",
}

# ---------------------------------------------------------------- SQLite
db_path = os.path.join(ROOT, "labour.db")
if os.path.exists(db_path):
    os.remove(db_path)
con = sqlite3.connect(db_path)
for name, df in [("jvr_annual", jvr_a), ("jvr_quarterly_de", jvr_q),
                 ("ur_annual", ur_a), ("ur_quarterly", ur_q),
                 ("employment", emp), ("ltu", ltu)]:
    df.to_sql(name, con, index=False)
con.commit()

# ---------------------------------------------------------------- helpers
def ols(y, X, names):
    """OLS with intercept; returns dict of coefs, SEs, t-stats, p-values, R2."""
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    dof = n - k
    s2 = float(resid @ resid / dof)
    cov = s2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    p = 2 * (1 - stats.t.cdf(np.abs(t), dof))
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - float((resid ** 2).sum()) / ss_tot
    return {"n": int(n), "r2": round(r2, 3),
            "coef": {n_: round(float(b), 4) for n_, b in zip(["const"] + names, beta)},
            "se": {n_: round(float(s), 4) for n_, s in zip(["const"] + names, se)},
            "p": {n_: (round(float(pp), 4) if pp >= 0.0001 else "<0.0001")
                  for n_, pp in zip(["const"] + names, p)}}

def corr(a, b):
    r, p = stats.pearsonr(a, b)
    return {"r": round(float(r), 3),
            "p": (round(float(p), 4) if p >= 0.0001 else "<0.0001"), "n": int(len(a))}

# ------------------------------------------------------- Germany annual core
de_jvr = (jvr_a[(jvr_a.geo == "DE") & (jvr_a.nace_r2 == "B-N")]
          .set_index("time")["value"].sort_index())
de_ur = (ur_a[(ur_a.geo == "DE") & (ur_a.age == "Y15-74")]
         .set_index("time")["value"].sort_index())
de_youth = (ur_a[(ur_a.geo == "DE") & (ur_a.age == "Y15-24")]
            .set_index("time")["value"].sort_index())
de_emp = (emp[(emp.geo == "DE") & (emp.age == "Y20-64")
              & (emp.indic_em == "EMP_LFS") & (emp.unit == "PC_POP")]
          .set_index("time")["value"].sort_index())
de_ltu = (ltu[(ltu.geo == "DE") & (ltu.unit == "PC_UNE")]
          .set_index("time")["value"].sort_index())
de_ltu_n = (ltu[(ltu.geo == "DE") & (ltu.unit == "THS_PER")]
            .set_index("time")["value"].sort_index())

annual = pd.DataFrame({"jvr": de_jvr, "ur": de_ur, "youth_ur": de_youth,
                       "emp_rate": de_emp, "ltu_share": de_ltu,
                       "ltu_ths": de_ltu_n})
annual["tightness"] = annual["jvr"] / annual["ur"]
annual["youth_gap"] = annual["youth_ur"] - annual["ur"]
annual["youth_ratio"] = annual["youth_ur"] / annual["ur"]
a10 = annual.loc[2010:2025]
R["de_annual"] = {int(y): {k: (round(float(v), 2) if pd.notna(v) else None)
                           for k, v in row.items()}
                  for y, row in a10.iterrows()}
R["de_annual_range"] = [int(annual.index.min()), int(annual.index.max())]

def chg(s, y0, y1):
    return round(float(s.loc[y1] - s.loc[y0]), 2)

R["changes_pp"] = {
    "ur_2010_2019": chg(de_ur, 2010, 2019),
    "ur_2019_2020": chg(de_ur, 2019, 2020),
    "ur_2022_2025": chg(de_ur, 2022, 2025),
    "ur_2010_2025": chg(de_ur, 2010, 2025),
    "jvr_2010_2019": chg(de_jvr, 2010, 2019),
    "jvr_2019_2020": chg(de_jvr, 2019, 2020),
    "jvr_2019_2022": chg(de_jvr, 2019, 2022),
    "jvr_2022_2025": chg(de_jvr, 2022, 2025),
    "jvr_2010_2025": chg(de_jvr, 2010, 2025),
    "emp_2010_2025": chg(de_emp, 2010, 2025),
    "ltu_2010_2025": chg(de_ltu, 2010, 2025),
    "ltu_2019_2020": chg(de_ltu, 2019, 2020),
    "youth_2010_2019": chg(de_youth, 2010, 2019),
    "youth_2022_2025": chg(de_youth, 2022, 2025),
}
R["levels"] = {
    "jvr_peak": [int(de_jvr.idxmax()), round(float(de_jvr.max()), 2)],
    "jvr_2010": round(float(de_jvr.loc[2010]), 2),
    "jvr_2019": round(float(de_jvr.loc[2019]), 2),
    "jvr_2025": round(float(de_jvr.loc[2025]), 2),
    "ur_2010": round(float(de_ur.loc[2010]), 2),
    "ur_2019": round(float(de_ur.loc[2019]), 2),
    "ur_2025": round(float(de_ur.loc[2025]), 2),
    "ur_min": [int(de_ur.idxmin()), round(float(de_ur.min()), 2)],
    "emp_2010": round(float(de_emp.loc[2010]), 1),
    "emp_2025": round(float(de_emp.loc[2025]), 1),
    "ltu_2010": round(float(de_ltu.loc[2010]), 1),
    "ltu_2025": round(float(de_ltu.loc[2025]), 1),
    "tightness_2010": round(float(annual.loc[2010, "tightness"]), 2),
    "tightness_2019": round(float(annual.loc[2019, "tightness"]), 2),
    "tightness_2022": round(float(annual.loc[2022, "tightness"]), 2),
    "tightness_2025": round(float(annual.loc[2025, "tightness"]), 2),
    "youth_ratio_2025": round(float(annual.loc[2025, "youth_ratio"]), 2),
    "youth_gap_2025": round(float(annual.loc[2025, "youth_gap"]), 1),
}
R["corr_annual"] = {
    "jvr_ur_2010_2025": corr(a10["jvr"], a10["ur"]),
    "emp_ur_2010_2025": corr(a10["emp_rate"], a10["ur"]),
    "ltu_ur_2010_2025": corr(a10["ltu_share"], a10["ur"]),
    "youth_ur_2010_2025": corr(a10["youth_ur"], a10["ur"]),
}
R["ols_annual_beveridge"] = ols(a10["jvr"].values, a10["ur"].values[:, None], ["ur"])

# ------------------------------------------------------- quarterly Beveridge
qj = (jvr_q[(jvr_q.s_adj == "SA") & (jvr_q.indic_em == "JVR")]
      .set_index("time")["value"].sort_index())
qv = (jvr_q[(jvr_q.s_adj == "NSA") & (jvr_q.indic_em == "JOBVAC")]
      .set_index("time")["value"].sort_index())
qu = (ur_q[(ur_q.geo == "DE") & (ur_q.s_adj == "SA")]
      .set_index("time")["value"].sort_index())
bev = pd.DataFrame({"jvr": qj, "ur": qu}).dropna()
bev = bev.loc["2010-Q1":"2025-Q4"]
bev["year"] = bev.index.str[:4].astype(int)
bev["era"] = np.where(bev["year"] <= 2019, "2010-2019",
                      np.where(bev["year"] <= 2021, "2020-2021", "2022-2025"))
R["quarters_n"] = len(bev)
R["quarterly_levels"] = {
    "jvr_sa_peak": [str(bev["jvr"].idxmax()), round(float(bev["jvr"].max()), 2)],
    "jvr_sa_trough_covid": [str(bev.loc["2020-Q1":"2020-Q4", "jvr"].idxmin()),
                            round(float(bev.loc["2020-Q1":"2020-Q4", "jvr"].min()), 2)],
    "jvr_sa_2020q2": round(float(bev.loc["2020-Q2", "jvr"]), 2),
    "jvr_sa_2019q4": round(float(bev.loc["2019-Q4", "jvr"]), 2),
    "ur_sa_2020q2": round(float(bev.loc["2020-Q2", "ur"]), 2),
    "ur_sa_2022q4": round(float(bev.loc["2022-Q4", "ur"]), 2),
    "ur_sa_2025q4": round(float(bev.loc["2025-Q4", "ur"]), 2),
    "jobvac_peak_nsa": [str(qv.idxmax()), int(qv.max())],
    "jobvac_2019q4_nsa": int(qv.loc["2019-Q4"]),
    "jobvac_2025q4_nsa": int(qv.loc["2025-Q4"]),
}
# annual mean vacancy count (NSA quarterly average)
qv_ann = qv.groupby(qv.index.str[:4]).mean()
R["jobvac_annual_mean"] = {int(y): int(v) for y, v in qv_ann.loc["2010":"2025"].items()}

pre = bev[bev["year"] <= 2019]
post = bev[bev["year"] >= 2020]
R["corr_quarterly"] = {
    "pooled": corr(bev["jvr"], bev["ur"]),
    "pre_covid_2010_2019": corr(pre["jvr"], pre["ur"]),
    "post_2020_2025": corr(post["jvr"], post["ur"]),
}
R["ols_beveridge_pooled"] = ols(bev["jvr"].values, bev["ur"].values[:, None], ["ur"])
R["ols_beveridge_pre"] = ols(pre["jvr"].values, pre["ur"].values[:, None], ["ur"])
R["ols_beveridge_post"] = ols(post["jvr"].values, post["ur"].values[:, None], ["ur"])
# shift test: post-2020 dummy + interaction
d = (bev["year"] >= 2020).astype(float).values
X = np.column_stack([bev["ur"].values, d, bev["ur"].values * d])
R["ols_beveridge_shift"] = ols(bev["jvr"].values, X, ["ur", "post2020", "ur_x_post2020"])
# mean JVR at comparable unemployment: quarters with UR in [3.0, 3.5)
for lbl, sub in [("pre", pre), ("post", post)]:
    band = sub[(sub["ur"] >= 3.0) & (sub["ur"] < 3.5)]
    R.setdefault("beveridge_band_ur_3_3p5", {})[lbl] = {
        "n": int(len(band)),
        "mean_jvr": round(float(band["jvr"].mean()), 2) if len(band) else None}

# ------------------------------------------------------- sectoral vacancies
SEC = {"C": "Manufacturing", "F": "Construction", "G-N": "Services",
       "J": "Information & communication", "Q": "Health & social work"}
sec = jvr_a[(jvr_a.geo == "DE") & (jvr_a.nace_r2.isin(SEC))]
sec_p = sec.pivot(index="time", columns="nace_r2", values="value")
R["sectoral"] = {int(y): {SEC[c]: round(float(v), 1) for c, v in row.items()
                          if pd.notna(v)}
                 for y, row in sec_p.loc[[2011, 2015, 2019, 2022, 2025]].iterrows()}
R["sectoral_changes"] = {}
for c, lbl in SEC.items():
    s = sec_p[c].dropna()
    R["sectoral_changes"][lbl] = {
        "2011_2019": round(float(s.loc[2019] - s.loc[2011]), 1),
        "2019_2022": round(float(s.loc[2022] - s.loc[2019]), 1),
        "2022_2025": round(float(s.loc[2025] - s.loc[2022]), 1),
        "max": [int(s.idxmax()), round(float(s.max()), 1)],
    }

# ------------------------------------------------------- EU comparison
jvr25 = (jvr_a[(jvr_a.time == 2025) & (jvr_a.nace_r2 == "B-N")]
         .set_index("geo")["value"])
jvr19 = (jvr_a[(jvr_a.time == 2019) & (jvr_a.nace_r2 == "B-N")]
         .set_index("geo")["value"])
ur25 = (ur_a[(ur_a.time == 2025) & (ur_a.age == "Y15-74")]
        .set_index("geo")["value"])
ur10 = (ur_a[(ur_a.time == 2010) & (ur_a.age == "Y15-74")]
        .set_index("geo")["value"])
eu = pd.DataFrame({"jvr2025": jvr25, "jvr2019": jvr19, "ur2025": ur25, "ur2010": ur10})
eu = eu.loc[GEOS]
eu["jvr_change_2019_2025"] = eu["jvr2025"] - eu["jvr2019"]
eu["ur_change_2010_2025"] = eu["ur2025"] - eu["ur2010"]
R["eu_2025"] = {g: {k: (round(float(v), 1) if pd.notna(v) else None)
                    for k, v in row.items()} for g, row in eu.iterrows()}
R["eu_2025_rank_jvr"] = [GEO_LBL[g] for g in eu["jvr2025"].sort_values(ascending=False).index]
R["corr_eu_cross"] = corr(eu["jvr2025"], eu["ur2025"])
R["de_vs_eu_jvr2025"] = round(float(eu.loc["DE", "jvr2025"] - eu.loc["EU27_2020", "jvr2025"]), 1)
R["de_vs_eu_ur2025"] = round(float(eu.loc["DE", "ur2025"] - eu.loc["EU27_2020", "ur2025"]), 1)

# latest quarterly unemployment (context only, vacancy data ends 2025-Q4)
R["ur_q_latest"] = {"2026-Q2": round(float(qu.loc["2026-Q2"]), 1)}

# ------------------------------------------------------- run documented SQL
sql_path = os.path.join(ROOT, "sql", "queries.sql")
sql_text = open(sql_path, encoding="utf-8").read()
sql_text = "\n".join(l for l in sql_text.splitlines()
                      if not l.strip().startswith("--"))
stmts = [s.strip() for s in sql_text.split(";") if s.strip()]
sql_checks = {}
cur = con.cursor()
for i, s in enumerate(stmts):
    try:
        cur.execute(s)
        rows = cur.fetchall()
        sql_checks[f"q{i+1}"] = {"rows": len(rows),
                                 "head": [[(round(v, 2) if isinstance(v, float) else v)
                                           for v in r] for r in rows[:3]]}
    except Exception as e:
        sql_checks[f"q{i+1}"] = {"error": str(e)}
R["sql_checks"] = sql_checks
con.close()

with open(os.path.join(PAPER, "analysis_results.json"), "w", encoding="utf-8") as f:
    json.dump(R, f, indent=1, ensure_ascii=False)
print("results written; quarters:", len(bev))
print(json.dumps({k: R[k] for k in ["levels", "changes_pp", "quarterly_levels"]}, indent=1))
print(json.dumps(R["ols_beveridge_shift"], indent=1))
print(json.dumps(R["ols_beveridge_pre"], indent=1), json.dumps(R["ols_beveridge_post"], indent=1))
print(json.dumps(R["sql_checks"], indent=1)[:800])
