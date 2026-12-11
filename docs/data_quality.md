# Data Quality

Before cleaning the data, I checked the original file for missing values, duplicates and unexpected codes.

- Customers: 30,000
- Duplicate IDs: 0
- Rows with missing values: 0
- Invalid credit limits: 0
- Undocumented education codes: 345 customers
- Undocumented marital status: 54 customers
- Negative statement balances: 1,930 customers
- Negative payments: 0 customers

I kept the original values. The lookup tables describe undocumented demographic codes as Unknown. Negative statement balances may represent credits or adjustments, so I kept them separate in the analysis. I count only positive repayment codes as delays. I did not use demographic information in the risk segmentation.

The results folder contains the checks. The SQL was checked using SQLite on the supplied CSV; DuckDB execution is still pending.
