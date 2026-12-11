from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(df):
    # Only information available before the proposed intervention
    df = df[(df.delayed_months == 0) & (df.avg_utilization > .25) & (df.avg_utilization <= .5)]
    df = df[['customer_id', 'credit_limit', 'avg_utilization']].sort_values('customer_id')
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df['experiment_group'] = 'Control'
    df.loc[df.index >= len(df) // 2, 'experiment_group'] = 'Treatment'
    df['new_credit_limit'] = df.credit_limit.astype(float)
    mask = df.experiment_group == 'Treatment'
    df.loc[mask, 'new_credit_limit'] = df.loc[mask, 'credit_limit'] * 1.20
    summary = df.groupby('experiment_group').agg(
        customers=('customer_id', 'count'),
        avg_credit_limit=('credit_limit', 'mean'),
        avg_utilization=('avg_utilization', 'mean'),
        total_new_limit=('new_credit_limit', 'sum')
    ).reset_index()
    summary.to_csv(ROOT / 'results/ab_summary.csv', index=False)
    return summary


if __name__ == '__main__':
    import duckdb
    with duckdb.connect(str(ROOT / 'data/credit.duckdb'), read_only=True) as con:
        df = con.execute('SELECT * FROM analytics_credit_risk').df()
    print(run(df))
