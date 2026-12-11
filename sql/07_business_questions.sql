-- portfolio
SELECT COUNT(*) AS customers, SUM(default_flag) AS defaults,
       ROUND(100.0 * AVG(default_flag), 2) AS default_pct,
       SUM(credit_limit) AS total_limit_twd,
       ROUND(AVG(credit_limit), 2) AS avg_limit_twd
FROM analytics_credit_risk;

-- repayment segments
SELECT behavior_segment, COUNT(*) AS customers, SUM(default_flag) AS defaults,
       ROUND(100.0 * AVG(default_flag), 2) AS default_pct,
       ROUND(100.0 * AVG(avg_utilization), 2) AS avg_utilization_pct
FROM analytics_credit_risk
GROUP BY behavior_segment ORDER BY default_pct;

-- utilization bands
WITH bands AS (
    SELECT *, CASE WHEN avg_utilization < 0 THEN 'Negative balance'
                   WHEN avg_utilization <= 0.25 THEN '0-25%'
                   WHEN avg_utilization <= 0.50 THEN '25-50%'
                   WHEN avg_utilization <= 0.75 THEN '50-75%'
                   WHEN avg_utilization <= 1 THEN '75-100%'
                   ELSE 'Above 100%' END AS utilization_band
    FROM analytics_credit_risk
)
SELECT utilization_band, COUNT(*) AS customers, SUM(default_flag) AS defaults,
       ROUND(100.0 * AVG(default_flag), 2) AS default_pct
FROM bands GROUP BY utilization_band ORDER BY default_pct;

-- september status
WITH segments AS (
    SELECT *, CASE WHEN september_status <= 0 THEN 'No positive delay'
                   WHEN september_status = 1 THEN '1 month delay'
                   ELSE '2+ months delay' END AS september_segment
    FROM analytics_credit_risk
)
SELECT september_segment, COUNT(*) AS customers, SUM(default_flag) AS defaults,
       ROUND(100.0 * AVG(default_flag), 2) AS default_pct
FROM segments GROUP BY september_segment ORDER BY default_pct;

-- Potential expansion segment (historical analysis, not approval)
SELECT COUNT(*) AS customers, SUM(credit_limit) AS total_credit_limit,
       AVG(credit_limit) AS avg_credit_limit, SUM(default_flag) AS defaults,
       ROUND(100.0 * AVG(default_flag), 2) AS default_pct
FROM analytics_credit_risk
WHERE delayed_months = 0 AND avg_utilization > 0.25 AND avg_utilization <= 0.50;
