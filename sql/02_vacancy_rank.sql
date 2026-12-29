-- Which BC industries struggle most to hire?

-- Vacancy rate only
CREATE OR REPLACE TABLE `jobMarketBc.jobMarketJobVacancy` AS
SELECT dates, industry, VALUE AS vacancy_rate
FROM `jobMarketBc.jobMarketClean`
WHERE Statistics = "Job vacancy rate";

-- Average over the latest four quarters, to even out the seasons
CREATE OR REPLACE TABLE `jobMarketBc.vacancyRank` AS
SELECT
  industry,
  ROUND(AVG(vacancy_rate), 2) AS avg_vacancy_rate,
  COUNT(*) AS quarters
FROM `jobMarketBc.jobMarketJobVacancy`
WHERE dates BETWEEN "2025-10" AND "2026-07"
GROUP BY industry;
