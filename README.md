# BC Job Market Analysis

**Question:** Which BC industries struggle most to hire, and are their offered wages rising faster?

**Written for:** a BC workforce planner deciding where to look first

**Data:** Statistics Canada, [table 14-10-0442-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410044201), quarterly, 2015 to Q3 2026

**Tools:** SQL (BigQuery), Python (pandas, matplotlib) for the charts

## The short answer

Seven of the 19 industries compared have a vacancy rate above the BC average of 3.23%. **Accommodation and food services is highest, at 5.42%.** Pay offers rose faster than average in four of the seven and slower in the other three: **health care, transportation and construction**.

Across all 19 industries, the link between vacancy rate and wage growth is weak (correlation 0.22). Hard-to-fill industries are not consistently the ones raising pay fastest.

![Vacancy rate by industry](charts/1_vacancy_rate.png)

## Findings

### 1. The hardest-to-fill industries split into two groups

![Vacancy rate against wage growth](charts/2_vacancy_vs_wage_growth.png)

| Industry | Vacancy rate | Offered wage, 2015-16 | Offered wage, 2025-26 | Growth | Against BC (+59.2%) |
|---|---|---|---|---|---|
| Accommodation and food | 5.42% | $12.34 | $20.31 | +64.6% | Faster |
| Other services | 4.33% | $17.85 | $28.86 | +61.7% | Faster |
| Agriculture, forestry, fishing and hunting | 3.88% | $13.40 | $24.55 | +83.2% | Faster |
| Admin and support, waste management | 3.63% | $16.60 | $28.88 | +73.9% | Faster |
| Health care and social assistance | 3.63% | $25.20 | $34.09 | +35.3% | Slower |
| Transportation and warehousing | 3.58% | $23.92 | $30.55 | +27.7% | Slower |
| Construction | 3.48% | $21.44 | $32.84 | +53.2% | Slower |

BC consumer prices rose about 32.5% over the same period ([table 18-10-0004-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000401), all items). So offered wages in transportation did not keep up with prices, and those in health care only just did.

### 2. Wages grew fastest where they started lowest

The starting wage tells you far more about wage growth than the vacancy rate does. Its correlation with growth is -0.85, against 0.22 for the vacancy rate.

One possible reason is the minimum wage. It rose about 75%, from [$10.45 before September 2016](https://news.gov.bc.ca/releases/2016JTST0139-001691) to [$18.25 in June 2026](https://www2.gov.bc.ca/gov/content/employment-business/employment-standards-advice/employment-standards/wages/minimum-wage). That would lift low-wage industries most, whether or not they were short of workers. This data can't prove it.

It also means fast growth is not the same as good pay. Accommodation and food offers rose 64.6%, but at $20.31 an hour they are still the lowest of the 19 industries.

### 3. Hiring pressure has eased, and health care has the most open jobs

![Vacancy rate over time](charts/3_vacancy_trend.png)

BC's vacancy rate peaked at 6.8% in Q2 2022 and was 3.4% in Q3 2026. Construction fell from 10.6% to 3.6% over the same period.

Health care averaged about 13,900 open jobs over the latest four quarters, the most of any industry and 17% of the BC total. Its vacancy rate was at or below the BC average for most of 2015 to 2019, but above it in each of the latest four quarters.

## Recommendations

1. **Look at health care first.** It has the most open jobs, an above-average vacancy rate and offers that only just kept pace with prices. Check which occupations are behind the vacancies before choosing between pay and training.
2. **Review pay in transportation and warehousing.** It has an above-average vacancy rate, and its offers grew less than prices did. Its rate was back below the BC average in Q3 2026, so confirm the problem is lasting.
3. **Don't treat accommodation and food as only a pay problem.** Offers rose faster than average and the vacancy rate is still the highest in BC. Look at turnover, hours and seasonal work, which this data doesn't cover.

## 1. Data exploration

The full table is loaded in BigQuery as `jobMarketBc.jobMarket`. Each row is one number for one quarter, location, industry and statistic.

### Columns

| No | Column | Type | Description |
|---|---|---|---|
| 1 | `_REF_DATE_` | STRING | Quarter, written as year and first month (2015-04 means Q2 2015) |
| 2 | `GEO` | STRING | Canada, or the province or territory |
| 3 | `DGUID` | STRING | Statistics Canada's ID code for the location |
| 4 | `North American Industry Classification System _NAICS_` | STRING | Industry name with its code in brackets |
| 5 | `Statistics` | STRING | What the number measures (see below) |
| 6 | `UOM` | STRING | Unit of measure |
| 7 | `UOM_ID` | INTEGER | ID code for the unit |
| 8 | `SCALAR_FACTOR` | STRING | What to multiply VALUE by, such as units or thousands |
| 9 | `SCALAR_ID` | INTEGER | ID code for the scalar factor |
| 10 | `VECTOR` | STRING | Unique ID for one data series over time |
| 11 | `COORDINATE` | STRING | The series' position in the table |
| 12 | `VALUE` | FLOAT | The number itself. Its meaning depends on `Statistics` |
| 13 | `STATUS` | STRING | Quality grade or missing-data flag (see below) |
| 14 | `SYMBOL` | STRING | Extra marker, such as preliminary or revised |
| 15 | `TERMINATED` | STRING | Marks a series that is no longer updated |
| 16 | `DECIMALS` | INTEGER | Number of decimal places in VALUE |

This project uses columns 1, 2, 4, 5, 12 and 13.

### Notes on types

- `_REF_DATE_` is text, not a date. Filtering with `BETWEEN` still works because every value is written as `YYYY-MM`.
- `VALUE` mixes wages, job counts and percentages, so always filter on `Statistics` before averaging.

### What `Statistics` measures

| Statistic | Meaning |
|---|---|
| Average offered hourly wage | Pay offered for open jobs |
| Job vacancies | Number of open jobs |
| Job vacancy rate | Share of all jobs, filled and open, that are open |
| Payroll employees | Number of people working |

### What `STATUS` means

| Status | Meaning |
|---|---|
| A | Excellent |
| B | Very good |
| C | Good |
| D | Acceptable |
| E | Use with caution |
| F | Too unreliable to publish |
| `..` | No data available |
| `x` | Hidden for confidentiality |

### Missing values

- Q2 and Q3 of 2020 have no data.
- `VALUE` is empty when a number is unreliable (F), confidential (`x`) or not available (`..`).
- `SYMBOL` and `TERMINATED` are empty in every row, so they aren't used.
- Every other column except `STATUS` is complete.

| Check | Whole table | British Columbia |
|---|---|---|
| Total rows | 292,320 | 20,880 |
| Rows with no `VALUE` | 132,682 (45%) | 4,820 (23%) |
| Rows with a blank `STATUS` | 6,510 | 169 |

British Columbia rows by status:

| Status | Rows | Has a value? |
|---|---|---|
| A | 3,421 | Yes |
| B | 3,532 | Yes |
| C | 2,845 | Yes |
| D | 3,763 | Yes |
| E | 2,330 | Yes |
| F | 3,405 | No |
| `x` | 814 | No |
| `..` | 601 | No |
| Blank | 169 | Yes |

None of the 169 blank-status rows are in the clean table.

SQL for these counts:

```sql
SELECT
  STATUS,
  COUNT(*) AS num_rows,
  COUNTIF(VALUE IS NULL) AS missing_value
FROM `jobMarketBc.jobMarket`
WHERE GEO = "British Columbia"
GROUP BY STATUS
ORDER BY STATUS;
```

## 2. Cleaning

| Decision | Why |
|---|---|
| Keep British Columbia only | The question is about BC |
| Drop status E and F | These estimates are the least reliable |
| Drop rows with no value | Nothing to analyze |
| Keep the total and the main sectors (two-digit codes) | Smaller sub-sectors are already counted inside them |

Dropping E and F left 15,145 rows. The last two filters brought that down to 3,676, saved as `jobMarketBc.jobMarketClean`.

```sql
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
```

## 3. Analysis

### Which industries struggle most to hire?

Averages the vacancy rate over the latest four quarters, so the seasons even out.

```sql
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
```

### Whose offered wages rose fastest?

Compares the average offered wage in 2015-16 with 2025-26.

```sql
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
```

### Are the hard-to-fill industries raising pay faster?

Joins the two results and compares each industry with the BC total.

```sql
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
```

## 4. Extra numbers for the findings

The correlations, open jobs and trend data come from [05_findings.sql](sql/05_findings.sql). The full list of queries is in [sql/](sql).

## 5. Limits

- The link between vacancies and wages is a comparison, not proof that one causes the other.
- Several industries sit close to the BC average, such as retail (3.13% against 3.23%), so a small revision could move them to another group.
- Mining, quarrying, and oil and gas is not compared, because its Q4 2025 vacancy rate was graded E.
- Offered wages leave out tips, overtime and bonuses, which matters most for accommodation and food.
- Public administration leaves out the federal and provincial governments, which the survey doesn't cover.
- Dropping E and F can leave gaps, especially for smaller industries.
- Industries missing any of the needed quarters are left out of the comparison.
- Wages are those offered in job postings, not what current workers earn.
- Wage growth is not adjusted for inflation.
- The data shows where hiring is hard, not why.

## Files

| Folder | What's in it |
|---|---|
| [sql/](sql) | The BigQuery queries, numbered in the order to run them |
| [data/](data) | The cleaned table and the query results, as CSV |
| [charts/](charts) | The charts and the Python script that draws them |

**To reproduce it:** download the full table from Statistics Canada, load it into BigQuery as `jobMarketBc.jobMarket`, and run the queries in order. To redraw the charts from `data/`, run `pip install pandas matplotlib`, then `python charts/make_charts.py`.

Contains information from Statistics Canada, used under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence).
