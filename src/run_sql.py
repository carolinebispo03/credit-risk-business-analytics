from pathlib import Path
import os
import duckdb

# Run the SQL files from the project folder
root = Path(__file__).resolve().parents[1]
os.chdir(root)

# Use a new database for the first run
file = root / 'data' / 'credit.duckdb'
if file.exists():
    raise SystemExit('Database already exists. Open it in DBeaver or use a new file.')

con = duckdb.connect(str(file))
try:
    con.execute('BEGIN TRANSACTION')
    for name in ['01_data_loading.sql', '03_create_dimensions.sql',
                 '04_data_modeling.sql', '05_analytics.sql']:
        con.execute((root / 'sql' / name).read_text(encoding='utf-8'))
        print(name, 'OK')
    con.execute('COMMIT')
except Exception:
    con.execute('ROLLBACK')
    raise
finally:
    con.close()
