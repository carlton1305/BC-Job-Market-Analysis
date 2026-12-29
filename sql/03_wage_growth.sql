-- Whose offered wages rose fastest?
-- Compares 2015-16 with 2025-26, using only industries with all four quarters in both years.
-- Growth is not adjusted for inflation.
CREATE OR REPLACE TABLE `jobMarketBc.wageGrowth` AS
WITH wages AS (
  SELECT
    industry,
    AVG(IF(dates BETWEEN "2015-10" AND "2016-07", VALUE, NULL)) AS start_wage,
    AVG(IF(dates BETWEEN "2025-10" AND "2026-07", VALUE, NULL)) AS end_wage
  FROM `jobMarketBc.jobMarketClean`
  WHERE Statistics = "Average offered hourly wage"
  GROUP BY industry
  HAVING COUNTIF(dates BETWEEN "2015-10" AND "2016-07") = 4
    AND COUNTIF(dates BETWEEN "2025-10" AND "2026-07") = 4
)
SELECT
  industry,
  ROUND(start_wage, 2) AS start_wage,
  ROUND(end_wage, 2) AS end_wage,
  ROUND((end_wage / start_wage - 1) * 100, 1) AS wage_growth_pct
FROM wages;
