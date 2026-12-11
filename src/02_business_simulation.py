from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Financial assumptions are monthly and hypothetical

def simulate(total_limit, increase, utilization, revenue_rate, funding_rate, loss_rate):
    additional_limit = total_limit * increase
    exposure = additional_limit * utilization
    revenue = exposure * revenue_rate
    funding = exposure * funding_rate
    losses = exposure * loss_rate
    contribution = revenue - funding - losses
    return dict(additional_limit=additional_limit, exposure=exposure,
                revenue=revenue, funding=funding, losses=losses,
                contribution=contribution)


def run(df):
    selected = df[(df.delayed_months == 0) & (df.avg_utilization > .25) & (df.avg_utilization <= .5)]
    total_limit = selected.credit_limit.sum()
    rows = []
    for scenario, loss in [('Optimistic', .005), ('Base', .01), ('Break-even', .017), ('Pessimistic', .03)]:
        result = simulate(total_limit, .20, .30, .025, .008, loss)
        rows.append(dict(scenario=scenario, loss_rate=loss, **result))
    pd.DataFrame(rows).to_csv(ROOT / 'results/scenarios.csv', index=False)
    return selected


if __name__ == '__main__':
    import duckdb
    with duckdb.connect(str(ROOT / 'data/credit.duckdb'), read_only=True) as con:
        df = con.execute('SELECT * FROM analytics_credit_risk ORDER BY customer_id').df()
    print(run(df).shape)
