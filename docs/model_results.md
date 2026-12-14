# Credit risk model

I used logistic regression as a simple baseline to see how well past financial behavior can identify next-month default. I split the customers into 24,000 training and 6,000 test records, keeping the default proportions similar. I used financial features only. The scaling and model fitting used only the training data.

| Metric | Held-out test |
|---|---:|
| ROC AUC | 0.725 |
| Accuracy | 80.78% |
| All-no-default accuracy | 77.88% |
| Precision at 0.50 | 65.32% |
| Recall at 0.50 | 27.96% |
| Average precision | 0.506 |
| Brier score | 0.144 |

The model missed 956 of 1,327 customers who defaulted in the test set. Accuracy alone is misleading because most customers did not default. I would investigate threshold selection on separate validation data, calibration, fairness and validation on a newer cohort before using this model for decisions. The random split is not a temporal validation; the dataset contains one historical outcome period.

## Follow-up experiment: model comparison

The original experiment above used an 80/20 split. For the follow-up, I kept the same 6,000 test customers and divided the remaining 24,000 into 18,000 training and 6,000 validation customers. Splits were stratified with random seed 42. The new comparison uses 7 and 43 financial features and a common 0.50 threshold. The target (next-month default) is not included as a feature. Demographic variables and customer ID are excluded.

| Model | Recall (7) | Recall (43) | Precision (43) | ROC AUC (43) |
|---|---:|---:|---:|---:|
| Logistic Regression | 27.88% | 32.10% | 62.28% | 0.744 |
| Decision Tree | 40.99% | 41.52% | 39.64% | 0.628 |
| Random Forest | 36.85% | 37.83% | 62.36% | 0.759 |
| XGBoost | 35.80% | 35.72% | 60.38% | 0.755 |
| LightGBM | 35.27% | 36.55% | 65.99% | 0.779 |

All values above are from the test set. LightGBM with 43 features had the highest validation ROC AUC (0.781). I selected a threshold of 0.257642 on validation to maximize recall while keeping validation precision at least 50%. Validation recall was 60.74%; test recall was 60.21% and precision 48.60%. This is an illustrative threshold, not a production policy.

| Actual outcome (test) | Predicted no default | Predicted default |
|---|---:|---:|
| No default, threshold 0.50 | 4,423 | 250 |
| Default, threshold 0.50 | 842 | 485 |
| No default, adjusted threshold | 3,828 | 845 |
| Default, adjusted threshold | 528 | 799 |

The follow-up uses Pandas for the new features, with the same original CSV as the ELT pipeline. The payment-to-previous-bill ratio is a proxy, not an exact measure of settlement; ratios are capped at 5 and set to zero when there is no positive prior bill, with positive bill counts included separately. Trends compare the last three months with the first three. Repayment codes 0 and -2 are not fully documented in the source, so their numerical differences should be treated with caution.

The most important individual features by validation permutation importance (ROC AUC decrease, two repeats) included September repayment status, number of delayed months, latest bill and average payment. Importance is not causal, and correlated features can mask each other.

Next I would study false negatives and investigate payment history, active debts, monthly income, account balances and cash flow. Those data are not available here. The effect of adding them is unknown. The test set has been explored before and is not a new independent holdout for future model development.

Reproduce with `python src/06_model_comparison.py`. Outputs:

- [Model comparison](../results/credit_feature_comparison.csv)
- [Threshold results](../results/credit_feature_thresholds.csv)
- [Feature importance](../results/credit_feature_importance.csv)

Experiment library versions: scikit-learn 1.8.0, XGBoost 3.1.3, LightGBM 4.6.0, Pandas 2.2.3, NumPy 2.3.5. Results may vary with library versions.
