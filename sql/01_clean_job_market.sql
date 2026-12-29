-- BC job market: cleaning query
-- Source: Statistics Canada, table 14-10-0442-01 (quarterly, from 2015)
-- Result: 3,676 rows, saved as jobMarketBc.jobMarketClean
--
-- Cleaning decisions
-- 1. Keep British Columbia only.
-- 2. Drop status F (too unreliable to publish) and E (use with caution).
-- 3. Drop rows with no value.
-- 4. Keep the all-industries total and the 20 main sectors (two-digit codes).
--    Three-digit codes are parts of those sectors, so keeping them would double count.
-- Known gap: there is no data for Q2 and Q3 of 2020.

CREATE TABLE `jobMarketBc.jobMarketClean` AS
Select _REF_DATE_ as dates, `North American Industry Classification System _NAICS_` as industry, Statistics, VALUE, STATUS
from `jobMarketBc.jobMarket`
where GEO = "British Columbia" and STATUS != "F" and STATUS != "E" and VALUE IS NOT NULL and (
    `North American Industry Classification System _NAICS_` = "Total, all industries"
    OR REGEXP_CONTAINS(
      `North American Industry Classification System _NAICS_`,
      r"\[\d{2}(-\d{2})?\]"
    )
  )
ORDER BY industry, Statistics, _REF_DATE_;
