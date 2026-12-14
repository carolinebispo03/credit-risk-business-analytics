from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             roc_auc_score, average_precision_score,
                             confusion_matrix, precision_recall_curve)
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
RESULTS.mkdir(exist_ok=True)

# Load the same CSV used in the SQL analysis.
df = pd.read_csv(ROOT / 'data/raw/uci_credit.csv').sort_values('ID').reset_index(drop=True)
y = df['default payment next month'].astype(int)

# Put the six months in chronological order (April to September).
bills = df[[f'BILL_AMT{i}' for i in range(1, 7)]].to_numpy()[:, ::-1]
payments = df[[f'PAY_AMT{i}' for i in range(1, 7)]].to_numpy()[:, ::-1]
status = df[['PAY_0', 'PAY_2', 'PAY_3', 'PAY_4', 'PAY_5', 'PAY_6']].to_numpy()[:, ::-1]
limit = df.LIMIT_BAL.to_numpy()
late = status > 0
assert df.ID.is_unique and (limit > 0).all() and not df.isna().any().any()

# Original seven financial features.
base = pd.DataFrame({
    'credit_limit': limit,
    'avg_bill': bills.mean(1),
    'avg_payment': payments.mean(1),
    'delayed_months': late.sum(1),
    'max_delay_code': status.max(1),
    'september_status': status[:, -1],
    'avg_utilization': bills.mean(1) / limit
})

# Check consecutive months with delays.
recent = slice(3, 6)
early = slice(0, 3)
streak = np.zeros(len(df), int)
longest = streak.copy()
for month in range(6):
    streak = np.where(late[:, month], streak + 1, 0)
    longest = np.maximum(longest, streak)

# Payment compared with the previous month's positive bill.
# This is an approximation, not an exact settlement rate.
prev_bill = np.maximum(bills[:, :-1], 0)
valid = prev_bill > 0
ratio = np.divide(payments[:, 1:], prev_bill,
                  out=np.zeros_like(prev_bill, dtype=float), where=valid)
ratio = np.clip(ratio, 0, 5)

# New financial features: recent behavior and changes over time.
new = pd.DataFrame({
    'latest_bill': bills[:, -1],
    'latest_payment': payments[:, -1],
    'latest_utilization': bills[:, -1] / limit,
    'peak_utilization': bills.max(1) / limit,
    'recent_utilization': bills[:, recent].mean(1) / limit,
    'bill_trend': (bills[:, recent].mean(1) - bills[:, early].mean(1)) / limit,
    'payment_trend': (payments[:, recent].mean(1) - payments[:, early].mean(1)) / limit,
    'bill_volatility': bills.std(1) / limit,
    'payment_volatility': payments.std(1) / limit,
    'zero_payment_months': (payments == 0).sum(1),
    'zero_payment_positive_prior_bill': ((payments[:, 1:] == 0) & valid).sum(1),
    'recent_delayed_months': late[:, recent].sum(1),
    'longest_delay_streak': longest,
    'current_delay_streak': streak,
    'delay_change': status[:, -1] - status[:, 0],
    'delay_increases': (np.diff(status, axis=1) > 0).sum(1),
    'average_payment_prior_bill_ratio': ratio.sum(1) / np.maximum(valid.sum(1), 1),
    'latest_payment_prior_bill_ratio': ratio[:, -1],
    'prior_positive_bill_months': valid.sum(1)
})

for i, month in enumerate(['apr', 'may', 'jun', 'jul', 'aug', 'sep']):
    if month != 'sep':
        new[f'{month}_repayment_status'] = status[:, i]
    new[f'{month}_bill_utilization'] = bills[:, i] / limit
    new[f'{month}_payment_to_limit'] = payments[:, i] / limit

expanded = pd.concat([base, new], axis=1)
assert np.isfinite(expanded).all().all()

# Keep the original test customers and split the rest for validation.
trainval, test = train_test_split(np.arange(len(df)), test_size=.2,
                                 random_state=42, stratify=y)
train, val = train_test_split(trainval, test_size=.25, random_state=42,
                              stratify=y.iloc[trainval])


def models():
    return {
        'Logistic Regression': make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=4),
        'XGBoost': XGBClassifier(n_estimators=100, random_state=42, n_jobs=4,
                                 eval_metric='logloss', tree_method='hist'),
        'LightGBM': LGBMClassifier(n_estimators=100, random_state=42, n_jobs=4, verbosity=-1)
    }


def evaluate(actual, probability, threshold):
    prediction = probability >= threshold
    tn, fp, fn, tp = confusion_matrix(actual, prediction, labels=[0, 1]).ravel()
    return {
        'threshold': threshold,
        'accuracy': accuracy_score(actual, prediction),
        'precision': precision_score(actual, prediction, zero_division=0),
        'recall': recall_score(actual, prediction),
        'roc_auc': roc_auc_score(actual, probability),
        'average_precision': average_precision_score(actual, probability),
        'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp
    }


# Compare all models with both feature sets at the same threshold.
rows = []
fitted = {}
for kind, X in [('original', base), ('expanded', expanded)]:
    for name, model in models().items():
        model.fit(X.iloc[train], y.iloc[train])
        fitted[kind, name] = model
        for split, idx in [('validation', val), ('test', test)]:
            probability = model.predict_proba(X.iloc[idx])[:, 1]
            rows.append(dict(features=kind, model=name, split=split,
                             **evaluate(y.iloc[idx], probability, .5)))
        print(kind, name, 'test recall:', round(rows[-1]['recall'], 4), flush=True)

metrics = pd.DataFrame(rows)
metrics.to_csv(RESULTS / 'credit_feature_comparison.csv', index=False)

# Select the best model using validation ROC AUC, not test results.
winner = metrics[metrics.split == 'validation'].sort_values('roc_auc', ascending=False).iloc[0]
kind, name = winner.features, winner.model
X = expanded if kind == 'expanded' else base
model = fitted[kind, name]
val_probability = model.predict_proba(X.iloc[val])[:, 1]
test_probability = model.predict_proba(X.iloc[test])[:, 1]

# Find the highest recall with at least 50% precision on validation.
# This is an experimental target, not a credit policy.
precision, recall, thresholds = precision_recall_curve(y.iloc[val], val_probability)
valid_idx = np.flatnonzero(precision[:-1] >= .50)
best = valid_idx[np.argmax(recall[valid_idx])]
cutoff = float(thresholds[best])

threshold_rows = []
for scenario, threshold in [('default', .5), ('selected_on_validation', cutoff)]:
    for split, idx, probability in [('validation', val, val_probability),
                                    ('test', test, test_probability)]:
        threshold_rows.append(dict(features=kind, model=name, scenario=scenario, split=split,
                                   **evaluate(y.iloc[idx], probability, threshold)))
threshold_results = pd.DataFrame(threshold_rows)
threshold_results.to_csv(RESULTS / 'credit_feature_thresholds.csv', index=False)
print('Selected model:', name, 'Features:', kind)
print(threshold_results.to_string(index=False))

# Measure how much each feature affects validation ROC AUC.
importance = permutation_importance(model, X.iloc[val], y.iloc[val], scoring='roc_auc',
                                    n_repeats=2, random_state=42, n_jobs=1)
feature_results = pd.DataFrame({
    'feature': X.columns,
    'auc_drop': importance.importances_mean,
    'std': importance.importances_std
}).sort_values('auc_drop', ascending=False)
feature_results.to_csv(RESULTS / 'credit_feature_importance.csv', index=False)
print(feature_results.head(10).to_string(index=False))
