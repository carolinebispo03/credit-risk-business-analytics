# Local setup (DBeaver)

1. Extract the project folder. The CSV is already in `data/raw/uci_credit.csv`.
2. Open DBeaver and create a DuckDB connection. Choose a new file `data/credit.duckdb` in the project folder. Download the driver if prompted.
3. Open a SQL editor for that connection. Open `sql/01_data_loading.sql` and replace the relative CSV path with the full local path, using forward slashes. Run the CREATE TABLE statement. It is intended for a new database.
4. Run `SELECT COUNT(*) FROM raw_credit_clients;` (expected: 30000). Refresh Tables in the navigator.
5. Open `02_data_quality.sql`. Run the queries one at a time (Ctrl+Enter in the default DBeaver keymap) and compare with `results/`.
6. Execute the entire `03_create_dimensions.sql`, `04_data_modeling.sql` and `05_analytics.sql` scripts in that order (Execute SQL Script from the SQL Editor menu). Refresh the navigator.
7. Run the validation and business questions scripts, one query at a time.
8. Try `SELECT * FROM vw_customer_profile ORDER BY customer_id LIMIT 5;` to see descriptions instead of codes.

Use either these manual steps OR the Python runner to create the database, not both. The scripts create objects once and will report errors if run again on the same objects. Do not delete an existing database containing other work. Close other programs using the database before rebuilding it.

Expected query outputs are supplied as CSV. They were calculated in SQLite against the real data, not captured from DBeaver or DuckDB.
