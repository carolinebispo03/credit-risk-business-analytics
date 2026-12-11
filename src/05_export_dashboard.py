from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def run(df):
    # Use the same bands as the SQL analysis
    labels = ['Negative balance', '0-25%', '25-50%', '50-75%', '75-100%', 'Above 100%']
    df = df.copy()
    df['utilization_band'] = pd.cut(df.avg_utilization,
        [-float('inf'), 0, .25, .5, .75, 1, float('inf')], labels=labels)
    # Zero belongs in 0-25%, not negative balance
    df.loc[df.avg_utilization == 0, 'utilization_band'] = '0-25%'
    summary = df.groupby(['behavior_segment','utilization_band'], observed=True).agg(
        customers=('customer_id','count'), defaults=('default_flag','sum'),
        total_limit=('credit_limit','sum'), avg_utilization=('avg_utilization','mean')
    ).reset_index()
    summary.to_csv(ROOT / 'results/dashboard_segments.csv', index=False)
    return summary


if __name__ == '__main__':
    import duckdb
    with duckdb.connect(str(ROOT / 'data/credit.duckdb'), read_only=True) as con:
        df = con.execute('SELECT * FROM analytics_credit_risk ORDER BY customer_id').df()
    print(run(df))
