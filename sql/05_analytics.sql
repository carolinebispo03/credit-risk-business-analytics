-- Financial behavior at customer level
CREATE VIEW analytics_credit_risk AS
WITH monthly_summary AS (
    SELECT customer_id,
           AVG(bill_amount) AS avg_bill,
           AVG(payment_amount) AS avg_payment,
           SUM(CASE WHEN repayment_status > 0 THEN 1 ELSE 0 END) AS delayed_months,
           MAX(repayment_status) AS max_delay_code,
           MAX(CASE WHEN reference_month = '2005-09-01' THEN repayment_status END) AS september_status
    FROM fact_monthly_credit
    GROUP BY customer_id
)
SELECT c.customer_id, c.credit_limit,
       m.avg_bill, m.avg_payment, m.delayed_months, m.max_delay_code,
       m.september_status,
       1.0 * m.avg_bill / NULLIF(c.credit_limit, 0) AS avg_utilization,
       o.default_flag,
       CASE WHEN m.delayed_months = 0 THEN 'No positive delays'
            WHEN m.delayed_months <= 2 THEN '1-2 delayed months'
            ELSE '3-6 delayed months' END AS behavior_segment
FROM dim_customers c
JOIN monthly_summary m ON c.customer_id = m.customer_id
JOIN fact_credit_outcome o ON c.customer_id = o.customer_id;
