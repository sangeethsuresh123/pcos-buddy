import sys
from pathlib import Path

CHATBOT_ROOT = Path(__file__).resolve().parent
LOCAL_ML = CHATBOT_ROOT / "backend" / "ml"
if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

from backend.ml.predictor import get_predictor

p = get_predictor()
print(f"Loaded: {p.is_loaded} | Models: {len(p.models)} | Weights: {p.model_weights}")

# Cycle(R/I): 2=Regular, 4=Irregular, 5=Unknown (verified from dataset)

# Healthy profile -> expect low risk
healthy = {
    "Age (yrs)": 25, "Blood Group": 11, "Pulse rate(bpm)": 72, "Hb(g/dl)": 12.5,
    "Cycle(R/I)": 2, "Cycle length(days)": 28, "Marraige Status (Yrs)": 0,
    "I   beta-HCG(mIU/mL)": 2.0, "II    beta-HCG(mIU/mL)": 180, "FSH(mIU/mL)": 5.7,
    "Waist:Hip Ratio": 0.80, "TSH (mIU/L)": 2.5, "PRL(ng/mL)": 20, "Vit D3 (ng/mL)": 25,
    "PRG(ng/mL)": 1.0, "RBS(mg/dl)": 90, "Weight gain(Y/N)": 0, "hair growth(Y/N)": 0,
    "Skin darkening (Y/N)": 0, "Hair loss(Y/N)": 0, "Reg.Exercise(Y/N)": 1,
    "Follicle No. (L)": 6, "Follicle No. (R)": 6,
}
r1 = p.predict(healthy)
print(f"\nHealthy (regular cycle, low follicles): {r1['probability_pcos']:.1%} | {r1['risk_level']}")

# Irregular + high follicles -> expect elevated risk
mod = {
    "Age (yrs)": 27, "Blood Group": 11, "Pulse rate(bpm)": 75, "Hb(g/dl)": 12.0,
    "Cycle(R/I)": 4, "Cycle length(days)": 45, "Marraige Status (Yrs)": 0,
    "I   beta-HCG(mIU/mL)": 2.0, "II    beta-HCG(mIU/mL)": 180, "FSH(mIU/mL)": 6.0,
    "Waist:Hip Ratio": 0.80, "TSH (mIU/L)": 2.5, "PRL(ng/mL)": 20, "Vit D3 (ng/mL)": 25,
    "PRG(ng/mL)": 1.0, "RBS(mg/dl)": 90, "Weight gain(Y/N)": 0, "hair growth(Y/N)": 0,
    "Skin darkening (Y/N)": 0, "Hair loss(Y/N)": 0, "Reg.Exercise(Y/N)": 1,
    "Follicle No. (L)": 14, "Follicle No. (R)": 12,
}
r2 = p.predict(mod)
print(f"Irregular cycle + high follicles: {r2['probability_pcos']:.1%} | {r2['risk_level']}")

# Classic PCOS profile -> expect high risk
pcos = {
    "Age (yrs)": 24, "Blood Group": 11, "Pulse rate(bpm)": 78, "Hb(g/dl)": 11.2,
    "Cycle(R/I)": 4, "Cycle length(days)": 60, "Marraige Status (Yrs)": 0,
    "I   beta-HCG(mIU/mL)": 1.2, "II    beta-HCG(mIU/mL)": 120, "FSH(mIU/mL)": 4.5,
    "Waist:Hip Ratio": 0.92, "TSH (mIU/L)": 4.0, "PRL(ng/mL)": 28, "Vit D3 (ng/mL)": 12,
    "PRG(ng/mL)": 0.5, "RBS(mg/dl)": 115, "Weight gain(Y/N)": 1, "hair growth(Y/N)": 1,
    "Skin darkening (Y/N)": 1, "Hair loss(Y/N)": 1, "Reg.Exercise(Y/N)": 0,
    "Follicle No. (L)": 18, "Follicle No. (R)": 16,
}
r3 = p.predict(pcos)
print(f"Classic PCOS (irregular + androgens + insulin): {r3['probability_pcos']:.1%} | {r3['risk_level']}")

# Severe profile -> expect high risk
severe = {
    "Age (yrs)": 28, "Blood Group": 11, "Pulse rate(bpm)": 82, "Hb(g/dl)": 10.8,
    "Cycle(R/I)": 4, "Cycle length(days)": 90, "Marraige Status (Yrs)": 3,
    "I   beta-HCG(mIU/mL)": 1.0, "II    beta-HCG(mIU/mL)": 100, "FSH(mIU/mL)": 3.8,
    "Waist:Hip Ratio": 0.95, "TSH (mIU/L)": 5.0, "PRL(ng/mL)": 30, "Vit D3 (ng/mL)": 8,
    "PRG(ng/mL)": 0.3, "RBS(mg/dl)": 140, "Weight gain(Y/N)": 1, "hair growth(Y/N)": 1,
    "Skin darkening (Y/N)": 1, "Hair loss(Y/N)": 1, "Reg.Exercise(Y/N)": 0,
    "Follicle No. (L)": 22, "Follicle No. (R)": 20,
}
r4 = p.predict(severe)
print(f"Severe PCOS (all markers): {r4['probability_pcos']:.1%} | {r4['risk_level']}")

# Real dataset patients: pull actual rows from the test set for ground-truth verification
import pandas as pd
test = pd.read_csv('/home/sangeethsuresh/projects/PCOS_Predictor/data/pcos_test_union.csv')
correct = 0
total = 0
for label in (0, 1):
    rows = test[test['PCOS (Y/N)'] == label]
    for _, row in rows.head(5).iterrows():
        feats = {k: float(v) for k, v in row.items() if k != 'PCOS (Y/N)'}
        res = p.predict(feats)
        pred = 1 if res['probability_pcos'] > 0.5 else 0
        ok = "✓" if pred == label else "✗"
        correct += (pred == label)
        total += 1
        print(f"{ok} actual={'PCOS' if label else 'no-PCOS'} -> pred={res['probability_pcos']:.1%} {res['risk_level']}")
print(f"\nReal patient check: {correct}/{total} correct")