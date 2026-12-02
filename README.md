# Germany's Tight Labour Market: Job Vacancies, Unemployment and the Beveridge Curve, 2010–2025

Research paper **#05** of the weekly data-analysis series. It analyses
Germany's labour market with Eurostat job vacancy and Labour Force
Survey data: how far vacancies rose and unemployment fell between 2010
and 2025, whether the Beveridge curve shifted after COVID-19, how tight
the market became, which sectors were shortest of workers, and who was
left behind.

## Key findings

- **The tightening decade.** The job vacancy rate in the business
  economy rose from **1.7% (2010) to 3.5% (2019)** while unemployment
  fell from **6.6% to 2.9%**, its lowest in the series.
- **The 2022 peak.** Vacancies surged to **4.7% in 2022** (4.9% in
  2022-Q2; **1,496,394 open posts** in 2022-Q4) while unemployment
  stayed near 3.1%. The vacancy-to-unemployment rate ratio peaked at
  **1.52**, up from 0.26 in 2010.
- **The Beveridge curve shifted outwards after 2020.** Pre-COVID fit
  (2010–2019): slope −0.39 (R² = 0.73). Post-2020 fit: slope −2.24
  (R² = 0.77). A shift model (R² = 0.83) finds the post-2020 intercept
  shift (+6.86) and interaction (−1.86) both highly significant
  (p < 0.001). At unemployment of 3.0–3.5%, the mean vacancy rate was
  **3.31% before COVID and 4.17% after** — 0.86 points higher at the
  same unemployment.
- **The cooling.** By 2025 vacancies had fallen to **2.8%** and
  unemployment risen to **3.8%**; tightness is back to 0.74, below its
  2019 level but nearly three times its 2010 level.
- **Sectors.** Construction was tightest throughout (7.3% vacancies in
  2022, still 4.1% in 2025); manufacturing loosest (2.9% in 2022,
  1.7% in 2025).
- **Europe, 2025.** Germany had the second-highest vacancy rate
  (2.8%) and second-lowest unemployment rate (3.8%) among the peers,
  behind only the Netherlands on vacancies (4.4%); EU27 average:
  2.1% vacancies, 6.0% unemployment.
- **Who was left behind.** Youth unemployment was **7.1% in 2025**,
  1.87 times the overall rate. Long-term unemployment more than
  halved: its share fell from 50.7% (2010) to 27.9% (2025), and the
  employment rate of 20–64-year-olds rose from 74.0% to 81.1%.

## Data

All data are public Eurostat datasets, downloaded through the Eurostat
dissemination API on 2 December 2026 (see `data/`):

| Dataset (Eurostat code) | Content |
|---|---|
| `jvs_a_rate_r2` | Job vacancy rate by NACE Rev. 2, annual, 2008–2025 |
| `jvs_q_nace2` | Job vacancy statistics, quarterly, 2010-Q1–2025-Q4 |
| `une_rt_a` | Unemployment rate by age, annual |
| `une_rt_q` | Unemployment rate, quarterly, seasonally adjusted |
| `lfsi_emp_a` | Employment and labour force, annual |
| `une_ltu_a` | Long-term unemployment, annual |

## Repository contents

| Path | Contents |
|---|---|
| `paper/paper.md` | The full paper text (Markdown) |
| `paper/paper.docx`, `paper/paper_twocol.docx` | The paper as Word documents (single- and two-column) |
| `paper/analysis.py` | The full analysis: every number in the paper, computed from the CSVs; writes `analysis_results.json` and builds `labour.db` |
| `paper/make_figures.py` | The 8 publication-quality figures (300 dpi) in `paper/figures/` |
| `paper/analysis_results.json` | All headline results |
| `paper/build_journal.py` | The journal-format Word builder used for the .docx files |
| `sql/queries.sql` | Documented SQL queries (SQLite) that rebuild the headline series |
| `src/download_data.py` | Downloads the six Eurostat datasets into `data/` |
| `data/` | The Eurostat CSVs as downloaded |

The paper PDF is **not** in this repository (it is filed separately with
the author's scientific reports). The LaTeX sources of the journal
versions are also kept out of the repository; the Markdown and Word
versions above carry the same text.

## Reproduce

```bash
pip install -r requirements.txt
python src/download_data.py   # refresh data/ from Eurostat (optional)
python paper/analysis.py      # results + labour.db
python paper/make_figures.py  # figures
```

The LaTeX journal versions (two-column, 7 pp; single-column, 12 pp)
are built from `paper/paper_body.tex` with `pdflatex`.

## Paper

Rana, R. (2026). *Germany's Tight Labour Market: Job Vacancies,
Unemployment and the Beveridge Curve, 2010–2025.* Manuscript prepared
for journal submission. All results are computed from the published
datasets cited in the paper; the complete analysis code is openly
available in this repository.
