-- Total records
SELECT COUNT(*) AS total_records FROM raw_credit_clients;

-- Duplicate ids
SELECT ID, COUNT(*) AS total FROM raw_credit_clients GROUP BY ID HAVING COUNT(*) > 1;

-- Missing records
SELECT COUNT(*) AS missing_records FROM raw_credit_clients
WHERE "ID" IS NULL
   OR "LIMIT_BAL" IS NULL
   OR "SEX" IS NULL
   OR "EDUCATION" IS NULL
   OR "MARRIAGE" IS NULL
   OR "AGE" IS NULL
   OR "PAY_0" IS NULL
   OR "PAY_2" IS NULL
   OR "PAY_3" IS NULL
   OR "PAY_4" IS NULL
   OR "PAY_5" IS NULL
   OR "PAY_6" IS NULL
   OR "BILL_AMT1" IS NULL
   OR "BILL_AMT2" IS NULL
   OR "BILL_AMT3" IS NULL
   OR "BILL_AMT4" IS NULL
   OR "BILL_AMT5" IS NULL
   OR "BILL_AMT6" IS NULL
   OR "PAY_AMT1" IS NULL
   OR "PAY_AMT2" IS NULL
   OR "PAY_AMT3" IS NULL
   OR "PAY_AMT4" IS NULL
   OR "PAY_AMT5" IS NULL
   OR "PAY_AMT6" IS NULL
   OR "default payment next month" IS NULL;

-- Sex
SELECT SEX, COUNT(*) AS customers FROM raw_credit_clients GROUP BY SEX ORDER BY SEX;

-- Education
SELECT EDUCATION, COUNT(*) AS customers FROM raw_credit_clients GROUP BY EDUCATION ORDER BY EDUCATION;

-- Marriage
SELECT MARRIAGE, COUNT(*) AS customers FROM raw_credit_clients GROUP BY MARRIAGE ORDER BY MARRIAGE;

-- Invalid limits
SELECT COUNT(*) AS invalid_limits FROM raw_credit_clients WHERE LIMIT_BAL <= 0;

-- Age range
SELECT MIN(AGE) AS min_age, MAX(AGE) AS max_age FROM raw_credit_clients;

-- Negative bill
SELECT COUNT(*) AS customers FROM raw_credit_clients WHERE BILL_AMT1 < 0 OR BILL_AMT2 < 0 OR BILL_AMT3 < 0 OR BILL_AMT4 < 0 OR BILL_AMT5 < 0 OR BILL_AMT6 < 0;

-- Negative pay
SELECT COUNT(*) AS customers FROM raw_credit_clients WHERE PAY_AMT1 < 0 OR PAY_AMT2 < 0 OR PAY_AMT3 < 0 OR PAY_AMT4 < 0 OR PAY_AMT5 < 0 OR PAY_AMT6 < 0;

-- Default
SELECT "default payment next month" AS default_flag, COUNT(*) AS customers FROM raw_credit_clients GROUP BY "default payment next month" ORDER BY default_flag;

-- Repayment codes
SELECT repayment_status, COUNT(*) AS monthly_records FROM (
SELECT PAY_0 AS repayment_status FROM raw_credit_clients
UNION ALL
SELECT PAY_2 AS repayment_status FROM raw_credit_clients
UNION ALL
SELECT PAY_3 AS repayment_status FROM raw_credit_clients
UNION ALL
SELECT PAY_4 AS repayment_status FROM raw_credit_clients
UNION ALL
SELECT PAY_5 AS repayment_status FROM raw_credit_clients
UNION ALL
SELECT PAY_6 AS repayment_status FROM raw_credit_clients
) AS statuses GROUP BY repayment_status ORDER BY repayment_status;
