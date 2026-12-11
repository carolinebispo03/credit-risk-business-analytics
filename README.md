# Credit Risk & Business Analytics


## Interactive Dashboard

[Click here to explore the interactive dashboard](https://carolinebispo03.github.io/credit-risk-business-analytics/dashboard.html)

This is an independent portfolio project about customer behavior and credit risk in digital banking.

## Business problem

How can a digital bank grow its credit portfolio while managing default risk and protecting customers' financial health?

## Data

I use the Default of Credit Card Clients dataset, with 30,000 customers in Taiwan in 2005. It includes credit limits, six months of bills and payments, and next-month default. All monetary values are in TWD.

## How the project works

Python collects the data. DuckDB stores the raw CSV. SQL handles data quality, lookup tables, modeling and business analysis. This is an ELT approach.

| Step | File |
|---|---|
| Collection | `src/01_data_collection.py` |
| Loading | `sql/01_data_loading.sql` |
| Quality | `sql/02_data_quality.sql` |
| Lookup tables | `sql/03_create_dimensions.sql` |
| Modeling | `sql/04_data_modeling.sql` |
| Analytical view | `sql/05_analytics.sql` |
| Validation | `sql/06_validate_model.sql` |
| Business questions | `sql/07_business_questions.sql` |

## First results

- 30,000 customers and 6,636 next-month defaults (22.12%).
- 180,000 monthly records after reshaping the data.
- Customers with more delayed months have higher observed default rates in this dataset.

See [business findings](docs/business_findings.md), [data dictionary](docs/data_dictionary.md), [data quality](docs/data_quality.md) and the [query outputs](results/).

## Run locally

From the project folder, install the libraries with `python -m pip install -r requirements.txt`. The raw CSV is included. The optional collection script can fetch the dataset if the local file is missing.

To build the database, run `python src/run_sql.py` once in a fresh project folder. Open `data/credit.duckdb` in DBeaver. Run the quality, validation and business questions scripts to see the query results. Alternatively, follow the manual steps in [local setup](docs/local_setup.md).

## Model, simulation and dashboard

I trained a logistic regression model on 24,000 customers and evaluated it on 6,000 held-out customers. ROC AUC was 0.725, accuracy 80.78% and recall 27.96% at a threshold of 0.50. The model is a baseline, not a production score.

The selected historical segment has 3,108 customers and 8.27% observed default. The financial simulator uses hypothetical monthly rates. The A/B test is a proposal, not a completed experiment.

- [Dashboard — simplified analysis report (download HTML and open locally)](dashboard.html)
- [Model results](docs/model_results.md)
- [Experiment design](docs/experiment_design.md)
- [Business findings](docs/business_findings.md)

To open the Streamlit dashboard, install the requirements and run `python -m streamlit run app.py`. It uses the included aggregate results, so the database is not required for viewing. To reproduce the results after building the database, run `python src/02_business_simulation.py`, `python src/03_ab_test.py`, `python src/04_credit_model.py` and `python src/05_export_dashboard.py` from the project folder.

## Project status

The SQL logic was run in SQLite on the supplied real CSV, and the Python model and simulation were executed on the resulting analytical view. The offline HTML dashboard includes these outputs. The DuckDB-specific loading and Streamlit runtime have not been tested in this environment. Online extraction remains untested. No real experiment, production deployment or generative AI feature has been implemented.

## Source and limitations

Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H. Data license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original Excel data was converted to CSV with descriptive column names. The code license, if applied, is separate from the dataset license.

These historical data are not Nubank data and do not represent today's Brazilian credit market. The results show associations, not causal effects or actual profitability. This is an educational project, not a credit decision tool.

Author: Caroline Bispo
