-- Documented SQL queries for the Germany labour-market / Beveridge-curve
-- project (#05). All tables are loaded from the Eurostat CSVs in ../data
-- (see src/download_data.py). Run against labour.db (SQLite).
-- Q1  Germany, annual vacancy rate (business economy, NACE B-N) and
--     unemployment rate side by side, 2010-2025.
SELECT j.time AS year, j.value AS jvr_bn, u.value AS ur_total
FROM jvr_annual j
JOIN ur_annual u
  ON u.time = j.time AND u.geo = j.geo AND u.age = 'Y15-74'
WHERE j.geo = 'DE' AND j.nace_r2 = 'B-N' AND j.time BETWEEN 2010 AND 2025
ORDER BY year;

-- Q2  Peak annual job vacancy rate in Germany (business economy).
SELECT time AS year, value AS jvr_bn
FROM jvr_annual
WHERE geo = 'DE' AND nace_r2 = 'B-N'
ORDER BY value DESC LIMIT 1;

-- Q3  Sectoral vacancy rates in Germany in the four anchor years.
SELECT time AS year, nace_r2 AS sector, value AS jvr
FROM jvr_annual
WHERE geo = 'DE' AND nace_r2 IN ('C', 'F', 'G-N', 'J', 'Q')
  AND time IN (2011, 2019, 2022, 2025)
ORDER BY year, sector;

-- Q4  Job vacancy rate ranking across the comparison countries, 2025.
SELECT geo, value AS jvr_2025
FROM jvr_annual
WHERE nace_r2 = 'B-N' AND time = 2025
ORDER BY value DESC;

-- Q5  Quarterly Beveridge-curve panel for Germany (seasonally adjusted):
--     vacancy rate matched to the unemployment rate, 2010-Q1 to 2025-Q4.
SELECT j.time AS quarter, j.value AS jvr_sa, u.value AS ur_sa
FROM jvr_quarterly_de j
JOIN ur_quarterly u
  ON u.time = j.time AND u.geo = 'DE' AND u.s_adj = 'SA'
WHERE j.geo = 'DE' AND j.s_adj = 'SA' AND j.indic_em = 'JVR'
  AND j.time BETWEEN '2010-Q1' AND '2025-Q4'
ORDER BY quarter;

-- Q6  Long-term unemployment as a share of all unemployment, Germany.
SELECT time AS year, value AS ltu_share_pct
FROM ltu
WHERE geo = 'DE' AND unit = 'PC_UNE'
  AND time BETWEEN 2010 AND 2025
ORDER BY year;

-- Q7  Youth (15-24) versus total unemployment gap, Germany.
SELECT y.time AS year, y.value AS youth_ur, t.value AS total_ur,
       ROUND(y.value - t.value, 1) AS gap_pp
FROM ur_annual y
JOIN ur_annual t
  ON t.time = y.time AND t.geo = y.geo AND t.age = 'Y15-74'
WHERE y.geo = 'DE' AND y.age = 'Y15-24' AND y.time BETWEEN 2010 AND 2025
ORDER BY year;

-- Q8  Labour-market tightness (vacancy rate / unemployment rate), Germany.
SELECT j.time AS year,
       ROUND(j.value / u.value, 2) AS tightness_jvr_over_ur
FROM jvr_annual j
JOIN ur_annual u
  ON u.time = j.time AND u.geo = j.geo AND u.age = 'Y15-74'
WHERE j.geo = 'DE' AND j.nace_r2 = 'B-N' AND j.time BETWEEN 2010 AND 2025
ORDER BY year;
