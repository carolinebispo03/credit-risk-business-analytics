-- One row per customer
CREATE TABLE dim_customers AS
SELECT CAST(ID AS INTEGER) AS customer_id,
       LIMIT_BAL AS credit_limit,
       CAST(SEX AS INTEGER) AS sex_id,
       CAST(EDUCATION AS INTEGER) AS education_id,
       CAST(MARRIAGE AS INTEGER) AS marriage_id,
       CAST(AGE AS INTEGER) AS age
FROM raw_credit_clients;

-- One row per customer and month
CREATE TABLE fact_monthly_credit AS
SELECT CAST(ID AS INTEGER) AS customer_id, '2005-09-01' AS reference_month,
       BILL_AMT1 AS bill_amount, PAY_AMT1 AS payment_amount,
       CAST(PAY_0 AS INTEGER) AS repayment_status
FROM raw_credit_clients
UNION ALL
SELECT CAST(ID AS INTEGER) AS customer_id, '2005-08-01' AS reference_month,
       BILL_AMT2 AS bill_amount, PAY_AMT2 AS payment_amount,
       CAST(PAY_2 AS INTEGER) AS repayment_status
FROM raw_credit_clients
UNION ALL
SELECT CAST(ID AS INTEGER) AS customer_id, '2005-07-01' AS reference_month,
       BILL_AMT3 AS bill_amount, PAY_AMT3 AS payment_amount,
       CAST(PAY_3 AS INTEGER) AS repayment_status
FROM raw_credit_clients
UNION ALL
SELECT CAST(ID AS INTEGER) AS customer_id, '2005-06-01' AS reference_month,
       BILL_AMT4 AS bill_amount, PAY_AMT4 AS payment_amount,
       CAST(PAY_4 AS INTEGER) AS repayment_status
FROM raw_credit_clients
UNION ALL
SELECT CAST(ID AS INTEGER) AS customer_id, '2005-05-01' AS reference_month,
       BILL_AMT5 AS bill_amount, PAY_AMT5 AS payment_amount,
       CAST(PAY_5 AS INTEGER) AS repayment_status
FROM raw_credit_clients
UNION ALL
SELECT CAST(ID AS INTEGER) AS customer_id, '2005-04-01' AS reference_month,
       BILL_AMT6 AS bill_amount, PAY_AMT6 AS payment_amount,
       CAST(PAY_6 AS INTEGER) AS repayment_status
FROM raw_credit_clients;

-- One outcome per customer
CREATE TABLE fact_credit_outcome AS
SELECT CAST(ID AS INTEGER) AS customer_id,
       '2005-10-01' AS outcome_month,
       CAST("default payment next month" AS INTEGER) AS default_flag
FROM raw_credit_clients;

-- Customer profile with descriptions
CREATE VIEW vw_customer_profile AS
SELECT c.customer_id, c.credit_limit, c.age,
       COALESCE(s.description, 'Unknown') AS sex,
       COALESCE(e.description, 'Unknown') AS education,
       COALESCE(m.description, 'Unknown') AS marriage
FROM dim_customers c
LEFT JOIN dim_sex s ON c.sex_id = s.sex_id
LEFT JOIN dim_education e ON c.education_id = e.education_id
LEFT JOIN dim_marriage m ON c.marriage_id = m.marriage_id;
