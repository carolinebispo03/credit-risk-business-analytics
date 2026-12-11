-- Run from the project folder or change the CSV path in DBeaver.
CREATE TABLE raw_credit_clients AS
SELECT *
FROM read_csv_auto('data/raw/uci_credit.csv', header = true);
