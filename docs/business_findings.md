# First business findings

The dataset has 30,000 customers. The observed default rate in the next month is 22.12% (6,636 customers).

Customers with no positive delay in the six-month history had a default rate of 11.71%. Customers with 3–6 delayed months had a rate of 59.99%.

This suggests that repayment history is useful for investigating credit risk. These are observed groups, not a predictive score. A customer without recorded delays can still default.

I would investigate whether repayment history and utilization together help identify customers for a controlled credit policy test. The dataset does not show the causal impact of credit limit changes, profitability, affordability or actual losses. I would not implement a policy based on these results alone.

Next: exploratory analysis, predictive validation, financial assumptions and an experiment proposal.

## Credit growth and simulation

The no-positive-delay segment with utilization above 25% and up to 50% has 3,108 customers, TWD 519,080,000 in credit limits and 257 observed defaults (8.27%). I would investigate this group, not automatically approve it. Low utilization alone does not establish demand or affordability.

Under hypothetical monthly assumptions (20% higher limits, 30% incremental usage, 2.5% revenue, 0.8% funding cost and 1% financial loss), the estimated incremental contribution is TWD 218,014 per month, before other costs. Break-even financial loss is 1.7% under these assumptions. A controlled test is needed to estimate real effects.

## Recommendation

Investigate a small, properly powered, risk-reviewed pilot rather than expanding credit immediately. The historical model has low recall at a 0.50 threshold and is not ready for production. See [model results](model_results.md) and [experiment design](experiment_design.md).
