from pathlib import Path
import json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, average_precision_score, confusion_matrix,
                             accuracy_score, precision_score, recall_score, roc_curve,
                             brier_score_loss)

ROOT = Path(__file__).resolve().parents[1]


def run(df):
    # Only financial information from April to September
    features = ['credit_limit', 'avg_bill', 'avg_payment', 'delayed_months',
                'max_delay_code', 'september_status', 'avg_utilization']
    X = df[features]
    y = df['default_flag'].astype(int)

    # Keep 20% of customers separate for evaluation
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=.20, random_state=42, stratify=y
    )

    # Scale using training data only, then train the model
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_train, y_train)
    probability = model.predict_proba(X_test)[:, 1]
    prediction = (probability >= .50).astype(int)

    # Evaluate on customers not used in training
    tn, fp, fn, tp = confusion_matrix(y_test, prediction, labels=[0, 1]).ravel()
    metrics = dict(train_customers=len(X_train), test_customers=len(X_test),
                   roc_auc=roc_auc_score(y_test, probability),
                   average_precision=average_precision_score(y_test, probability),
                   accuracy=accuracy_score(y_test, prediction),
                   baseline_accuracy=1-y_test.mean(),
                   precision=precision_score(y_test, prediction),
                   recall=recall_score(y_test, prediction),
                   brier=brier_score_loss(y_test, probability),
                   threshold=.50, tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp))
    (ROOT / 'results/model_metrics.json').write_text(json.dumps(metrics, indent=2))
    fpr, tpr, _ = roc_curve(y_test, probability)
    pd.DataFrame({'fpr': fpr, 'tpr': tpr}).to_csv(ROOT / 'results/roc_curve.csv', index=False)
    pd.DataFrame({'feature': features, 'coefficient': model[-1].coef_[0]}).to_csv(
        ROOT / 'results/model_coefficients.csv', index=False)
    # Test-only threshold exploration, not a selected production threshold
    rows = []
    for threshold in [.2, .3, .4, .5, .6, .7]:
        pred = (probability >= threshold).astype(int)
        rows.append({'threshold': threshold, 'precision': precision_score(y_test, pred, zero_division=0),
                     'recall': recall_score(y_test, pred), 'flagged': int(pred.sum())})
    pd.DataFrame(rows).to_csv(ROOT / 'results/model_thresholds.csv', index=False)
    return metrics


if __name__ == '__main__':
    import duckdb
    with duckdb.connect(str(ROOT / 'data/credit.duckdb'), read_only=True) as con:
        df = con.execute('SELECT * FROM analytics_credit_risk ORDER BY customer_id').df()
    print(run(df))
