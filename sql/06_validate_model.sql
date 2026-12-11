-- table counts
SELECT 'dim_customers' AS table_name, COUNT(*) AS total FROM dim_customers
UNION ALL SELECT 'fact_monthly_credit', COUNT(*) FROM fact_monthly_credit
UNION ALL SELECT 'fact_credit_outcome', COUNT(*) FROM fact_credit_outcome
UNION ALL SELECT 'vw_customer_profile', COUNT(*) FROM vw_customer_profile
UNION ALL SELECT 'analytics_credit_risk', COUNT(*) FROM analytics_credit_risk;

-- duplicate months
SELECT customer_id, reference_month, COUNT(*) AS total FROM fact_monthly_credit GROUP BY customer_id, reference_month HAVING COUNT(*) > 1;

-- missing months
SELECT customer_id, COUNT(*) AS total FROM fact_monthly_credit GROUP BY customer_id HAVING COUNT(*) <> 6;

-- unmatched months
SELECT COUNT(*) AS unmatched FROM fact_monthly_credit m LEFT JOIN dim_customers c ON m.customer_id = c.customer_id WHERE c.customer_id IS NULL;

-- duplicate profiles
SELECT customer_id, COUNT(*) AS total FROM vw_customer_profile GROUP BY customer_id HAVING COUNT(*) > 1;
