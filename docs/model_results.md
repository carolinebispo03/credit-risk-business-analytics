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
