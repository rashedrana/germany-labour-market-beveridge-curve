#!/usr/bin/env python3
"""Figures for the Germany labour-market / Beveridge-curve paper (#05).

Reads the Eurostat CSVs in ../data and analysis_results.json; writes
8 publication-quality figures (300 dpi) to figures/.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.expanduser("~/workspace/germany-labour-market-beveridge-curve")
DATA = os.path.join(ROOT, "data")
FIG = os.path.join(ROOT, "paper", "figures")
os.makedirs(FIG, exist_ok=True)
R = json.load(open(os.path.join(ROOT, "paper", "analysis_results.json")))

plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 100,
    "savefig.dpi": 300, "axes.spines.top": False, "axes.spines.right": False,
})
BLUE, RED, TEAL, ORANGE, GREY = "#1f4e79", "#c0392b", "#148f77", "#d35400", "#7f8c8d"

jvr_a = pd.read_csv(os.path.join(DATA, "eurostat_jvs_a_rate_r2.csv"))
jvr_q = pd.read_csv(os.path.join(DATA, "eurostat_jvs_q_nace2_de.csv"))
ur_a = pd.read_csv(os.path.join(DATA, "eurostat_une_rt_a.csv"))
ur_q = pd.read_csv(os.path.join(DATA, "eurostat_une_rt_q.csv"))
emp = pd.read_csv(os.path.join(DATA, "eurostat_lfsi_emp_a.csv"))
ltu = pd.read_csv(os.path.join(DATA, "eurostat_une_ltu_a.csv"))

de_jvr = (jvr_a[(jvr_a.geo == "DE") & (jvr_a.nace_r2 == "B-N")]
          .set_index("time")["value"].sort_index().loc[2010:2025])
de_ur = (ur_a[(ur_a.geo == "DE") & (ur_a.age == "Y15-74")]
         .set_index("time")["value"].sort_index().loc[2010:2025])
years = de_jvr.index.values


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name))
    plt.close(fig)
    print("wrote", name)


# ---- Fig 1: annual JVR and UR, Germany 2010-2025 -------------------------
fig, ax1 = plt.subplots(figsize=(8.2, 4.4))
ax1.plot(years, de_jvr.values, "o-", color=BLUE, lw=2, label="Job vacancy rate")
ax1.set_ylabel("Job vacancy rate (% of posts)", color=BLUE)
ax1.set_ylim(0, 5.5)
ax1.set_xticks(years)
ax1.set_xticklabels(years, rotation=45)
ax1.annotate("Peak 4.7% (2022)", xy=(2022, 4.7), xytext=(2018.6, 5.1),
             arrowprops=dict(arrowstyle="->", color=BLUE), color=BLUE, fontsize=9)
ax2 = ax1.twinx()
ax2.plot(years, de_ur.values, "s-", color=RED, lw=2, label="Unemployment rate")
ax2.set_ylabel("Unemployment rate (% of labour force)", color=RED)
ax2.set_ylim(0, 8)
ax2.spines["top"].set_visible(False)
ax1.set_title("Germany: job vacancy rate and unemployment rate, 2010-2025")
ax1.set_xlabel("Year")
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False)
save(fig, "fig1_jvr_ur_annual.png")

# ---- Fig 2: quarterly Beveridge curve ------------------------------------
qj = (jvr_q[(jvr_q.s_adj == "SA") & (jvr_q.indic_em == "JVR")]
      .set_index("time")["value"].sort_index())
qu = (ur_q[(ur_q.geo == "DE") & (ur_q.s_adj == "SA")]
      .set_index("time")["value"].sort_index())
bev = pd.DataFrame({"jvr": qj, "ur": qu}).dropna().loc["2010-Q1":"2025-Q4"]
bev["year"] = bev.index.str[:4].astype(int)
bev["era"] = np.where(bev["year"] <= 2019, "2010-2019",
                      np.where(bev["year"] <= 2021, "2020-2021", "2022-2025"))
fig, ax = plt.subplots(figsize=(8.2, 5.0))
cols = {"2010-2019": BLUE, "2020-2021": ORANGE, "2022-2025": TEAL}
for era, g in bev.groupby("era"):
    ax.scatter(g["ur"], g["jvr"], s=42, color=cols[era], label=era, alpha=0.85,
               edgecolor="white", linewidth=0.5)
for lbl, sub, c in [("2010-2019 fit", bev[bev["year"] <= 2019], BLUE),
                    ("2020-2025 fit", bev[bev["year"] >= 2020], TEAL)]:
    b, a = np.polyfit(sub["ur"], sub["jvr"], 1)
    xs = np.linspace(sub["ur"].min(), sub["ur"].max(), 10)
    ax.plot(xs, a + b * xs, "--", color=c, lw=1.6, label=lbl)
ax.set_xlabel("Unemployment rate, seasonally adjusted (%)")
ax.set_ylabel("Job vacancy rate, seasonally adjusted (%)")
ax.set_title("Beveridge curve, Germany, quarterly 2010-Q4 to 2025-Q4")
ax.legend(frameon=False, loc="upper right")
ax.annotate("2022-Q2: 4.9% vacancies\nat 3.1% unemployment",
            xy=(3.1, 4.9), xytext=(3.9, 4.6),
            arrowprops=dict(arrowstyle="->", color=TEAL), fontsize=9)
save(fig, "fig2_beveridge_quarterly.png")

# ---- Fig 3: tightness + vacancy counts ------------------------------------
ann = pd.DataFrame(R["de_annual"]).T
qv = (jvr_q[(jvr_q.s_adj == "NSA") & (jvr_q.indic_em == "JOBVAC")]
      .set_index("time")["value"].sort_index())
qv_ann = qv.groupby(qv.index.str[:4]).mean().loc["2010":"2025"] / 1000.0
fig, ax1 = plt.subplots(figsize=(8.2, 4.4))
ax1.bar(years, qv_ann.values, color="#aed6f1", edgecolor=BLUE, label="Vacancies (thousands, annual mean)")
ax1.set_ylabel("Job vacancies, thousands (annual mean of quarters)")
ax1.set_ylim(0, 1600)
ax1.set_xticks(years)
ax1.set_xticklabels(years, rotation=45)
ax2 = ax1.twinx()
ax2.plot(years, ann["tightness"].values, "o-", color=RED, lw=2, label="Tightness (JVR / UR)")
ax2.set_ylabel("Tightness: vacancy rate / unemployment rate", color=RED)
ax2.set_ylim(0, 1.8)
ax2.spines["top"].set_visible(False)
ax1.set_title("Labour-market tightness and the number of vacancies, Germany")
ax1.set_xlabel("Year")
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False)
save(fig, "fig3_tightness_vacancies.png")

# ---- Fig 4: sectoral vacancy rates ----------------------------------------
SEC = {"C": "Manufacturing", "F": "Construction", "G-N": "Services",
       "J": "Information & communication", "Q": "Health & social work"}
sec = jvr_a[(jvr_a.geo == "DE") & (jvr_a.nace_r2.isin(SEC))]
sec_p = sec.pivot(index="time", columns="nace_r2", values="value").loc[2011:2025]
fig, ax = plt.subplots(figsize=(8.2, 4.6))
scols = {"C": BLUE, "F": ORANGE, "G-N": TEAL, "J": "#7d3c98", "Q": RED}
for c in ["C", "F", "G-N", "J", "Q"]:
    ax.plot(sec_p.index, sec_p[c], "o-", ms=3.5, lw=1.8, color=scols[c], label=SEC[c])
ax.set_ylabel("Job vacancy rate (%)")
ax.set_xlabel("Year")
ax.set_title("Job vacancy rates by sector, Germany, 2011-2025")
ax.set_xticks(sec_p.index)
ax.set_xticklabels(sec_p.index, rotation=45)
ax.legend(frameon=False, loc="upper left", fontsize=9)
save(fig, "fig4_sectoral_jvr.png")

# ---- Fig 5: EU comparison 2025 --------------------------------------------
eu = pd.DataFrame(R["eu_2025"]).T
order = ["NL", "DE", "FR", "EU27_2020", "IT", "PL", "ES"]
lbls = ["Netherlands", "Germany", "France", "EU27", "Italy", "Poland", "Spain"]
x = np.arange(len(order))
fig, ax = plt.subplots(figsize=(8.2, 4.6))
w = 0.38
ax.bar(x - w / 2, eu.loc[order, "jvr2025"], w, color=BLUE, label="Job vacancy rate 2025")
ax.bar(x + w / 2, eu.loc[order, "ur2025"], w, color=RED, label="Unemployment rate 2025")
ax.set_xticks(x)
ax.set_xticklabels(lbls, rotation=30, ha="right")
ax.set_ylabel("Percent")
ax.set_title("Job vacancy and unemployment rates, 2025: Germany and peers")
ax.legend(frameon=False, loc="upper right")
for i, g in enumerate(order):
    ax.text(i - w / 2, eu.loc[g, "jvr2025"] + 0.25, f"{eu.loc[g, 'jvr2025']:.1f}",
            ha="center", fontsize=8)
    ax.text(i + w / 2, eu.loc[g, "ur2025"] + 0.25, f"{eu.loc[g, 'ur2025']:.1f}",
            ha="center", fontsize=8)
ax.set_ylim(0, 12)
save(fig, "fig5_eu_2025.png")

# ---- Fig 6: youth vs total unemployment ------------------------------------
fig, ax = plt.subplots(figsize=(8.2, 4.4))
ax.plot(years, ann["youth_ur"].values, "o-", color=ORANGE, lw=2, label="Youth (15-24)")
ax.plot(years, ann["ur"].values, "s-", color=RED, lw=2, label="Total (15-74)")
ax.set_ylabel("Unemployment rate (%)")
ax.set_xlabel("Year")
ax.set_title("Youth unemployment stays near twice the overall rate, Germany")
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45)
ax.legend(frameon=False, loc="upper right")
save(fig, "fig6_youth_ur.png")

# ---- Fig 7: employment rate + long-term unemployment share ------------------
fig, ax1 = plt.subplots(figsize=(8.2, 4.4))
ax1.plot(years, ann["emp_rate"].values, "o-", color=TEAL, lw=2,
         label="Employment rate, age 20-64")
ax1.set_ylabel("Employment rate, age 20-64 (%)", color=TEAL)
ax1.set_ylim(70, 84)
ax1.set_xticks(years)
ax1.set_xticklabels(years, rotation=45)
ax2 = ax1.twinx()
ax2.plot(years, ann["ltu_share"].values, "s-", color=RED, lw=2,
         label="Long-term unemployed, % of unemployed")
ax2.set_ylabel("Long-term unemployed (% of all unemployed)", color=RED)
ax2.set_ylim(0, 60)
ax2.spines["top"].set_visible(False)
ax1.set_title("Employment rose while long-term unemployment halved, Germany")
ax1.set_xlabel("Year")
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="center left", frameon=False)
save(fig, "fig7_emp_ltu.png")

# ---- Fig 8: annual Beveridge curve -----------------------------------------
fig, ax = plt.subplots(figsize=(8.2, 5.0))
ax.plot(de_ur.values, de_jvr.values, "-", color=GREY, lw=1.2, alpha=0.7)
ax.scatter(de_ur.values, de_jvr.values, s=55, color=BLUE, zorder=3,
           edgecolor="white", linewidth=0.6)
for y in [2010, 2013, 2016, 2019, 2020, 2022, 2025]:
    ax.annotate(str(y), (de_ur.loc[y], de_jvr.loc[y]),
                textcoords="offset points", xytext=(7, 5), fontsize=9)
ax.set_xlabel("Unemployment rate, annual (%)")
ax.set_ylabel("Job vacancy rate, annual (%)")
ax.set_title("Beveridge curve, Germany, annual 2010-2025 (path through time)")
save(fig, "fig8_beveridge_annual.png")
print("all figures done")
