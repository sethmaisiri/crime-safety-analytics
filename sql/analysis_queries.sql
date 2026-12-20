-- Analysis queries for the Somerville crime table (written to run on MySQL 8 and SQLite 3.25+).
-- In MySQL run  USE crime_safety;  first.

-- 1. Incidents per year with year-over-year change (window function)
SELECT year,
       COUNT(*) AS incidents,
       ROUND(100.0 * (COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY year)) / LAG(COUNT(*)) OVER (ORDER BY year), 1) AS yoy_pct
FROM incidents
GROUP BY year
ORDER BY year;

-- 2. Fair comparison for the partial latest year: dated incidents from 1 Jan to 5 Nov of each year
--    (change '11' and '5' to the latest month/day in your data)
SELECT year, COUNT(*) AS incidents_to_date
FROM incidents
WHERE occurred_date IS NOT NULL
  AND (month < 11 OR (month = 11 AND CAST(SUBSTR(CAST(occurred_date AS CHAR), 9, 2) AS UNSIGNED) <= 5))
GROUP BY year
ORDER BY year;

-- 3. Category mix and share
SELECT category, COUNT(*) AS incidents,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM incidents
GROUP BY category
ORDER BY incidents DESC;

-- 4. Top 10 offense types
SELECT offense_type, COUNT(*) AS incidents,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM incidents
GROUP BY offense_type
ORDER BY incidents DESC
LIMIT 10;

-- 5. Incidents by ward, and each ward's most common offense type (CTE + ROW_NUMBER)
WITH ward_offense AS (
    SELECT ward, offense_type, COUNT(*) AS n,
           ROW_NUMBER() OVER (PARTITION BY ward ORDER BY COUNT(*) DESC) AS rn
    FROM incidents WHERE ward IS NOT NULL
    GROUP BY ward, offense_type
), ward_total AS (
    SELECT ward, COUNT(*) AS incidents FROM incidents WHERE ward IS NOT NULL GROUP BY ward
)
SELECT t.ward, t.incidents, o.offense_type AS top_offense_type
FROM ward_total t JOIN ward_offense o ON o.ward = t.ward AND o.rn = 1
ORDER BY t.incidents DESC;

-- 6. Shift split
SELECT shift, COUNT(*) AS incidents,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM incidents
WHERE shift IS NOT NULL
GROUP BY shift
ORDER BY incidents DESC;

-- 7. Seasonality: average incidents per calendar month across complete years (2017-2025)
SELECT month, ROUND(AVG(cnt), 1) AS avg_incidents
FROM (SELECT year, month, COUNT(*) AS cnt
      FROM incidents
      WHERE month IS NOT NULL AND year < 2026
      GROUP BY year, month) m
GROUP BY month
ORDER BY month;

-- 8. Biggest year-on-year movers within offense types (2023 -> 2024)
WITH c AS (SELECT offense_type, year, COUNT(*) AS n FROM incidents GROUP BY offense_type, year)
SELECT a.offense_type, a.n AS in_2023, b.n AS in_2024, b.n - a.n AS change,
       ROUND(100.0 * (b.n - a.n) / a.n, 1) AS change_pct
FROM c a JOIN c b ON a.offense_type = b.offense_type AND a.year = 2023 AND b.year = 2024
WHERE a.n >= 50
ORDER BY change DESC;

-- 9. Shoplifting by year
SELECT year, COUNT(*) AS shoplifting_incidents
FROM incidents
WHERE offense = 'Shoplifting'
GROUP BY year
ORDER BY year;
