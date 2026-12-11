# Data Understanding

Project: Credit Risk & Business Analytics  
Author: Caroline Bispo

## 1. About the dataset

Before starting the analysis, I wanted to understand what information was available and how it could help me investigate credit risk and customer behavior.

I am using the Default of Credit Card Clients dataset from the UCI Machine Learning Repository.

| Information | Description |
|---|---|
| Country | Taiwan |
| Period | April to September 2005 |
| Target period | October 2005 |
| Customers | 30,000 |
| Columns | 25 |
| Currency | New Taiwan dollar (TWD) |
| Original format | Excel (.xls) |
| Project format | CSV (`data/raw/uci_credit.csv`) |

The original Excel file has two header rows. I kept the descriptive column names when converting it to CSV. Each row represents one customer.

## 2. Data dictionary

### Customer information

| Column | Description |
|---|---|
| ID | Unique customer ID |
| LIMIT_BAL | Credit limit granted to the customer |
| SEX | Sex recorded in the dataset |
| EDUCATION | Education level |
| MARRIAGE | Marital status |
| AGE | Age in years |

Some of these columns contain numeric codes instead of descriptions.

| Column | Code | Meaning |
|---|---:|---|
| SEX | 1 | Male |
| SEX | 2 | Female |
| EDUCATION | 1 | Graduate school |
| EDUCATION | 2 | University |
| EDUCATION | 3 | High school |
| EDUCATION | 4 | Other |
| EDUCATION | 0, 5, 6 | Not documented |
| MARRIAGE | 1 | Married |
| MARRIAGE | 2 | Single |
| MARRIAGE | 3 | Other |
| MARRIAGE | 0 | Not documented |

I decided to keep the original codes and treat undocumented values as unknown if I use them in future analyses. For now, my risk analysis will focus on financial behavior rather than demographic information.

### Financial history

The dataset contains six months of repayment status, statement balances and payment amounts.

| Month | Repayment status | Statement balance | Payment amount |
|---|---|---|---|
| September | PAY_0 | BILL_AMT1 | PAY_AMT1 |
| August | PAY_2 | BILL_AMT2 | PAY_AMT2 |
| July | PAY_3 | BILL_AMT3 | PAY_AMT3 |
| June | PAY_4 | BILL_AMT4 | PAY_AMT4 |
| May | PAY_5 | BILL_AMT5 | PAY_AMT5 |
| April | PAY_6 | BILL_AMT6 | PAY_AMT6 |

- `PAY_0` to `PAY_6`: repayment status for each month (there is no `PAY_1` in the original file).
- `BILL_AMT1` to `BILL_AMT6`: amount of each monthly credit card statement, in TWD.
- `PAY_AMT1` to `PAY_AMT6`: amount paid in each month, in TWD.

A statement balance is not necessarily the amount spent during that month. Also, I cannot assume that a payment made in one month corresponds to the statement issued in that same month.

### Repayment status

| Code | Meaning |
|---:|---|
| -2 | Usually interpreted as no consumption* |
| -1 | Payment on time |
| 0 | Usually interpreted as revolving credit* |
| 1 | One month overdue |
| 2 | Two months overdue |
| 3 | Three months overdue |
| 4 | Four months overdue |
| 5 | Five months overdue |
| 6 | Six months overdue |
| 7 | Seven months overdue |
| 8 | Eight months overdue |
| 9 | Nine months overdue or more (not observed in this file) |

\* The original UCI documentation does not define -2 and 0. These interpretations come from supplementary material. For my analysis, I will count only positive codes as observed delays, without assuming that the other codes all mean the same thing.

### Target variable

`default payment next month` tells me whether a customer defaulted in the month after the observed financial history.

| Code | Meaning |
|---:|---|
| 0 | No default in the following month |
| 1 | Default in the following month |

This is the main outcome I want to investigate. It will not be used as an input feature in a future predictive model.

## 3. First look at the data

I checked the original data before deciding which transformations would be necessary.

| Check | Result |
|---|---:|
| Total customers | 30,000 |
| Columns | 25 |
| Missing values | 0 |
| Duplicate IDs | 0 |
| Duplicate rows | 0 |
| Credit limits equal to or below zero | 0 |
| Total credit limit | TWD 5,024,529,680 |
| Average credit limit | TWD 167,484.32 |
| Minimum / maximum credit limit | TWD 10,000 / 1,000,000 |
| Age range | 21–79 |
| Customers with negative statement balances | 1,930 |
| Negative statement values | 3,932 |
| Negative payment values | 0 |
| Customers with undocumented education codes | 345 |
| Customers with undocumented marital status | 54 |
| Customers without next-month default | 23,364 (77.88%) |
| Customers with next-month default | 6,636 (22.12%) |

One thing I noticed is that some customers have negative statement balances. I will keep these values because they may represent credits or adjustments. The dataset does not explain the exact reason.

Zero values will also be kept. A zero payment or statement balance is not the same as missing information.

## 4. How I plan to organize the data

The original dataset has one row per customer, with the monthly information spread across several columns. I want to transform this structure into monthly records to make the SQL analysis easier.

| Table / view | Description | Expected rows |
|---|---|---:|
| `dim_customers` | Customer ID, credit limit, sex, education, marital status and age | 30,000 |
| `fact_monthly_credit` | One record per customer and month, with statement, payment and repayment status | 180,000 |
| `fact_credit_outcome` | One next-month default outcome per customer | 30,000 |
| `analytics_credit_risk` | Customer-level analytical view | 30,000 |

I will use Python to collect the data and SQL to load, prepare and query it in DuckDB. The reference dimensions are created directly in SQL. The raw CSV will be kept unchanged. After loading the data, I still need to check row counts, unique keys and relationships between the tables. The lookup dimensions have primary keys. Other tables are checked with separate validation queries.

## 5. Indicators for the analysis

These are the first indicators I want to work with:

| Indicator | Calculation |
|---|---|
| Average statement balance (`avg_bill`) | Average of the six monthly statement balances |
| Average payment (`avg_payment`) | Average of the six monthly payments |
| Delayed months (`delayed_months`) | Number of months with a positive repayment status |
| Average credit utilization (`avg_utilization`) | Average statement balance divided by credit limit |
| Behavior segment (`behavior_segment`) | No delayed months, 1–2 delayed months or 3+ delayed months |
| Observed default rate | Customers with default divided by total customers |

Credit utilization here is an approximation based on statement balances. It can be negative or above 100%. The behavior segments are descriptive groups, not a validated credit score.

## 6. Questions I want to answer

- Do customers with more delayed payments have a higher default rate?
- Is higher credit utilization associated with default?
- Is credit utilization alone enough to explain default, or is payment history more relevant?
- Under different financial assumptions, could increasing credit limits for selected customers improve profitability without adding too much risk?

These are questions and hypotheses for the next stages, not conclusions yet.

## 7. Limitations

The data is from Taiwan in 2005, so it does not represent current Brazilian banking customers or Nubank's portfolio.

I also do not have information about customer income, interest rates, transaction-level spending, funding costs, actual losses or customer profitability. The dataset does not show what happens when a credit limit is increased.

Because of this, financial scenarios will need to use clearly identified assumptions. The observed one-month default rate cannot be treated as an annual loss rate, and a default flag does not tell me how much money was lost.

The analysis can identify associations but cannot prove that a credit policy will cause better results. If I develop a predictive model, I will separate training and test customers. There is only one outcome period, so I cannot properly validate the model on a later period with this dataset alone.

I will not use demographic variables to recommend credit limits in this project. This choice alone does not guarantee fairness. Any real credit decision would require further validation, including customer affordability and controlled testing.

## 8. Sources

- Yeh, I. (2009). *Default of Credit Card Clients*. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H
- Dataset documentation: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
- Supplementary repayment code interpretation: https://inseaddataanalytics.github.io/INSEADAnalytics/CourseSessions/ClassificationProcessCreditCardDefault.html
- License: CC BY 4.0 — https://creativecommons.org/licenses/by/4.0/. The original Excel file was converted to CSV without intentional changes to the raw values.

Next step: load and prepare the data in DuckDB using SQL.
