-- Project 15 KPI queries (fully real published data).
-- Table: published_labour_market (one row per indicator observation,
-- with source_url and source_type on every row).

-- Saudi unemployment trend by quarter
SELECT quarter, value_pct AS saudi_unemployment_pct
FROM published_labour_market
WHERE measure = 'unemployment_rate' AND population = 'saudi' AND sex = 'total'
ORDER BY quarter;

-- Latest quarter: unemployment by population and sex
SELECT population, sex, value_pct AS unemployment_pct, source_type
FROM published_labour_market
WHERE measure = 'unemployment_rate'
  AND quarter = (SELECT MAX(quarter) FROM published_labour_market)
ORDER BY population, sex;

-- Saudi participation vs employment ratio (the denominator story)
SELECT p.quarter,
       p.value_pct AS saudi_participation_pct,
       e.value_pct AS saudi_employment_ratio_pct,
       ROUND(p.value_pct - e.value_pct, 1) AS gap_pp
FROM published_labour_market p
JOIN published_labour_market e
  ON e.quarter = p.quarter AND e.population = p.population AND e.sex = p.sex
WHERE p.measure = 'participation_rate' AND e.measure = 'employment_ratio'
  AND p.population = 'saudi' AND p.sex = 'total'
ORDER BY p.quarter;

-- Source audit: rows by source type (primary GASTAT PDF vs secondary)
SELECT source_type, press_only, COUNT(*) AS rows,
       COUNT(DISTINCT source_url) AS distinct_urls,
       SUM(source_url IS NULL OR source_url = '') AS missing_urls
FROM published_labour_market
GROUP BY source_type, press_only;
