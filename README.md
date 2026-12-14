# Credit Risk & Business Analytics

Independent portfolio project about customer behavior, credit risk and growth opportunities in digital banking.

[View the interactive dashboard](https://carolinebispo03.github.io/credit-risk-business-analytics/dashboard.html)

## Business problem

How can a digital bank grow its credit portfolio while managing default risk and protecting customers' financial health?

My goal was to understand customer behavior, identify possible growth opportunities and evaluate which information could help predict default.

## Data and tools

I used the Default of Credit Card Clients dataset: 30,000 customers in Taiwan in 2005, with credit limits and six months of bills, payments and repayment status, followed by next-month default. Amounts are in TWD.

- Python: data collection, model training, feature engineering and financial simulation.
- DuckDB and SQL: data loading, quality checks, dimensional modeling and business analysis (ELT).
- HTML and Streamlit: interactive dashboards.

The main SQL scripts are in [`sql/`](sql/), and the Python scripts are in [`src/`](src/).

## Business analysis

The portfolio had 6,636 next-month defaults (22.12%). Customers with more months of delayed payments had higher observed default rates.

I found a segment of 3,108 customers with no positive delays in the previous six months and average credit utilization above 25% and up to 50%. Their observed default rate was 8.27%, compared with 22.12% for the whole portfolio.

This is a group worth investigating, not an automatic recommendation to increase credit limits. I would first assess affordability, demand for additional credit and expected contribution. The financial simulation uses hypothetical rates, and the A/B test is a proposal, not an experiment that has already been conducted.

## Machine learning

I started with logistic regression and seven financial features. Accuracy was 80.78%, but recall was only 27.96%. The model missed 956 of 1,327 customers who actually defaulted in the test set.

This made me question whether the model was solving the business problem. I compared five algorithms and expanded the feature set from 7 to 43 using the same dataset. New features include recent bills and payments, utilization trends, consecutive delays and payment-to-previous-bill ratios.

For this comparison, I used 18,000 customers for training, 6,000 for validation and 6,000 for testing. The table shows test results at a threshold of 50% for the 43-feature models.

| Model | Accuracy | Precision | Recall | ROC AUC |
|---|---:|---:|---:|---:|
| Logistic Regression | 80.68% | 62.28% | 32.10% | 0.744 |
| Decision Tree | 73.08% | 39.64% | 41.52% | 0.628 |
| Random Forest | 81.20% | 62.36% | 37.83% | 0.759 |
| XGBoost | 80.60% | 60.38% | 35.72% | 0.755 |
| LightGBM | 81.80% | 65.99% | 36.55% | 0.779 |

I selected LightGBM based on validation ROC AUC. With the original seven features, its test recall was 35.27%; with 43 features, it reached 36.55%. The extra features helped, but the largest change came from adjusting the classification threshold.

| LightGBM (43 features) | Threshold 50% | Adjusted threshold 25.76% |
|---|---:|---:|
| Recall | 36.55% | 60.21% |
| Precision | 65.99% | 48.60% |
| Accuracy | 81.80% | 77.12% |
| Defaults identified | 485 | 799 |
| Defaults missed | 842 | 528 |
| Non-defaults incorrectly flagged | 250 | 845 |

The threshold was selected on the validation set, targeting at least 50% precision while maximizing recall. Test precision was 48.60%, below that target. The model identifies more customers who default, but it also flags more customers who do not. ROC AUC remains 0.779 because the model's scores did not change.

See [model results](docs/model_results.md) for the detailed comparison and [CSV outputs](results/).

## Final analysis and next steps

My main finding is that predicting credit risk is not only about choosing the best algorithm. It is also about having the right information.

The current dataset shows how customers use credit and how they have paid in the past, but it does not show their full ability to pay. A customer can have no previous delays and still be facing financial difficulties.

To investigate how to improve the model, I would look for:

- Payment history: minimum payments, renegotiations and delays at other institutions.
- Active debts: loans, financing, monthly installments and total outstanding debt.
- Account balance: average balance, available savings and recent cash flow.
- Income: monthly income, changes in income and the share of income committed to debt.

I would first analyze the 528 missed defaults to understand what the current model is not capturing. Then I would compare models with and without the additional information on the same eligible population, using data available before the prediction date. The goal would be to improve recall without increasing false positives too much.

These are hypotheses, not tested results. The extra information is not available in this dataset. The best decision threshold would depend on financial losses, the cost of reviewing customers and the impact on customers. I would not use the current model to automatically approve or restrict credit.

## Run locally

Install the libraries from the project folder:

```bash
python -m pip install -r requirements.txt
```

The raw CSV is included in `data/raw/uci_credit.csv`. The optional collection script can fetch the dataset if needed.

For the SQL analysis, run `python src/run_sql.py` once in a fresh project folder and open `data/credit.duckdb` in DBeaver. See [local setup](docs/local_setup.md).

To reproduce the original simulation, A/B test allocation and logistic regression baseline after creating the database:

```bash
python src/02_business_simulation.py
python src/03_ab_test.py
python src/04_credit_model.py
python src/05_export_dashboard.py
```

To reproduce the extended model comparison (reads the included CSV directly and creates the features in Pandas):

```bash
python src/06_model_comparison.py
```

The results are saved in `results/credit_feature_*.csv`. The interactive HTML dashboard uses the included results. To view the Streamlit version, run `python -m streamlit run app.py`.

## Documentation

- [Business findings](docs/business_findings.md)
- [Data dictionary](docs/data_dictionary.md)
- [Data quality](docs/data_quality.md)
- [Model results](docs/model_results.md)
- [Experiment design](docs/experiment_design.md)

## Limitations and source

Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H. Data license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The historical data are not Nubank data and do not represent today's Brazilian credit market. The original SQL logic was checked in SQLite; the extended machine learning experiment uses Pandas. DuckDB-specific execution, Streamlit runtime and online extraction have not been validated in this environment. The test set was also used in earlier exploratory work, so truly new data, calibration and fairness checks are needed before any practical use.

This is an educational project, not a production credit decision tool. AI was used to support code and documentation development.

**Caroline Bispo**
