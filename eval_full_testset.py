import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

CHATBOT_ROOT = Path(__file__).resolve().parent
LOCAL_ML = CHATBOT_ROOT / "backend" / "ml"
if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

from backend.ml.predictor import get_predictor

p = get_predictor()
assert p.is_loaded, "Predictor failed to load"

test = pd.read_csv('/home/sangeethsuresh/projects/PCOS_Predictor/data/pcos_test_union.csv')
y_true, y_prob = [], []
for _, row in test.iterrows():
    y_true.append(int(row['PCOS (Y/N)']))
    feats = {k: float(v) for k, v in row.items() if k != 'PCOS (Y/N)'}
    res = p.predict(feats)
    y_prob.append(res['probability_pcos'])

y_prob = np.array(y_prob)
y_pred = (y_prob > 0.5).astype(int)
y_true = np.array(y_true)

print(f"n = {len(y_true)}")
print(f"Accuracy:  {accuracy_score(y_true, y_pred):.4f}")
print(f"F1:        {f1_score(y_true, y_pred):.4f}")
print(f"Precision: {precision_score(y_true, y_pred):.4f}")
print(f"Recall:    {recall_score(y_true, y_pred):.4f}")
print(f"Class distribution: no-PCOS={int((y_true==0).sum())}, PCOS={int((y_true==1).sum())}")
print(f"Mean prob | actual no-PCOS: {y_prob[y_true==0].mean():.3f}")
print(f"Mean prob | actual PCOS:    {y_prob[y_true==1].mean():.3f}")