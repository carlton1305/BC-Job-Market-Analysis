-- Extra numbers behind the findings

-- How strong are the links? CORR runs from -1 to 1, and 0 means no straight-line link.
-- 19 industries, each counted equally.
SELECT
  ROUND(CORR(avg_vacancy_rate, wage_growth_pct), 2) AS vacancy_vs_growth,
  ROUND(CORR(start_wage, wage_growth_pct), 2) AS start_wage_vs_growth,
  COUNT(*) AS industries
FROM `jobMarketBc.industryCompare`;

-- How many open jobs does each industry have? Average of the latest four quarters.
CREATE OR REPLACE TABLE `jobMarketBc.openJobs` AS
SELECT
  industry,
  ROUND(AVG(VALUE)) AS avg_open_jobs,
  COUNT(*) AS quarters
FROM `jobMarketBc.jobMarketClean`
WHERE Statistics = "Job vacancies" AND dates BETWEEN "2025-10" AND "2026-07"
GROUP BY industry;

-- Vacancy rate over time, for the trend chart
SELECT dates, industry, vacancy_rate
FROM `jobMarketBc.jobMarketJobVacancy`
WHERE industry IN (
  "Total, all industries",
  "Accommodation and food services [72]",
  "Health care and social assistance [62]",
  "Transportation and warehousing [48-49]",
  "Construction [23]"
)
ORDER BY industry, dates;
