#!/usr/bin/env python3
"""Download Eurostat labour-market data (JSON-stat API) to data/ as CSVs.

Sources (all Eurostat, accessed 2 December 2026):
  jvs_a_rate_r2 : Job vacancy rate, annual (NACE Rev. 2), 2008-2025
  jvs_q_nace2   : Job vacancy statistics, quarterly (2001-2025)
  une_rt_a      : Unemployment rate, annual
  une_rt_q      : Unemployment rate, quarterly (seasonally adjusted)
  lfsi_emp_a    : Employment and labour force, annual
  une_ltu_a     : Long-term unemployment, annual
"""
import json, os, requests
import pandas as pd

ROOT = os.path.expanduser("~/workspace/germany-labour-market-beveridge-curve")
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
GEOS = ["DE", "FR", "IT", "ES", "NL", "PL", "EU27_2020", "EA20"]

def fetch(ds, params, out):
    r = requests.get(BASE + ds, params={**params, "format": "JSON", "lang": "EN"}, timeout=120)
    r.raise_for_status()
    j = r.json()
    dims = j["dimension"]
    ids = list(dims.keys())
    # build cartesian index of dimension categories
    cats = [list(dims[d]["category"]["index"].keys()) for d in ids]
    # json-stat value keys are flat indices in row-major order over dims
    import itertools
    rows = []
    sizes = [len(c) for c in cats]
    for flat_idx, val in j.get("value", {}).items():
        idx = int(flat_idx)
        coord = []
        rem = idx
        for s in reversed(sizes):
            coord.append(rem % s); rem //= s
        coord = list(reversed(coord))
        row = {d: cats[k][coord[k]] for k, d in enumerate(ids)}
        row["value"] = val
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA, out), index=False)
    print(out, len(df), "rows; updated:", j.get("updated"))
    return df

# 1. Annual job vacancy rate, NACE breakdowns, DE + peers
fetch("jvs_a_rate_r2",
      {"geo": GEOS, "nace_r2": ["B-N", "B-S", "B-E", "C", "F", "G-N", "J", "Q"],
       "sizeclas": "TOTAL", "unit": "AVG_A", "sinceTimePeriod": "2008"},
      "eurostat_jvs_a_rate_r2.csv")
# 2. Quarterly vacancy stats (numbers + rate), DE, business economy
fetch("jvs_q_nace2",
      {"geo": "DE", "nace_r2": "B-N", "sizeclas": "TOTAL", "sinceTimePeriod": "2010-Q1"},
      "eurostat_jvs_q_nace2_de.csv")
# 3. Annual unemployment rate, total + youth + prime-age
fetch("une_rt_a",
      {"geo": GEOS, "age": ["Y15-74", "Y15-24", "Y25-74"], "sex": "T",
       "unit": "PC_ACT", "sinceTimePeriod": "2005"},
      "eurostat_une_rt_a.csv")
# 4. Quarterly unemployment rate, seasonally adjusted, DE + peers
fetch("une_rt_q",
      {"geo": GEOS, "age": "Y15-74", "sex": "T", "unit": "PC_ACT",
       "s_adj": "SA", "sinceTimePeriod": "2010-Q1"},
      "eurostat_une_rt_q.csv")
# 5. Employment rate 20-64 + labour force 15-74 (thousands)
fetch("lfsi_emp_a",
      {"geo": GEOS, "age": ["Y20-64", "Y15-74"], "sex": "T",
       "indic_em": ["EMP_LFS", "ACT"], "sinceTimePeriod": "2005"},
      "eurostat_lfsi_emp_a.csv")
# 6. Long-term unemployment
fetch("une_ltu_a",
      {"geo": GEOS, "age": "Y15-74", "sex": "T", "indic_em": "LTU",
       "unit": ["PC_UNE", "PC_ACT", "THS_PER"], "sinceTimePeriod": "2005"},
      "eurostat_une_ltu_a.csv")
print("done")
