-- Are the hard-to-fill industries raising pay faster?
-- Compares each industry with the BC all-industries total.
CREATE OR REPLACE TABLE `jobMarketBc.industryCompare` AS
WITH joined AS (
  SELECT v.industry, v.avg_vacancy_rate, w.start_wage, w.end_wage, w.wage_growth_pct
  FROM `jobMarketBc.vacancyRank` AS v
  JOIN `jobMarketBc.wageGrowth` AS w ON v.industry = w.industry
  WHERE v.quarters = 4
),
bc AS (
  SELECT avg_vacancy_rate AS bc_rate, wage_growth_pct AS bc_growth
  FROM joined
  WHERE industry = "Total, all industries"
)
SELECT
  j.*,
  RANK() OVER (ORDER BY j.avg_vacancy_rate DESC) AS vacancy_rank,
  CASE
    WHEN j.avg_vacancy_rate > bc_rate AND j.wage_growth_pct > bc_growth THEN "Hard to fill, pay rising faster"
    WHEN j.avg_vacancy_rate > bc_rate THEN "Hard to fill, pay not keeping up"
    WHEN j.wage_growth_pct > bc_growth THEN "Easier to fill, pay rising faster"
    ELSE "Easier to fill, pay rising slower"
  END AS category
FROM joined AS j
CROSS JOIN bc
WHERE j.industry != "Total, all industries";
