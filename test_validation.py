"""Test missing feature validation."""
import sys
from pathlib import Path

CHATBOT_ROOT = Path(__file__).resolve().parent
LOCAL_ML = CHATBOT_ROOT / "backend" / "ml"
if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

from backend.ml.predictor import PCOSPredictor

predictor = PCOSPredictor()
predictor.load()

print(f"Required features ({len(predictor.feature_names)}):")
for f in predictor.feature_names:
    print(f"  {f}")

print("\n--- Test 1: Missing features (should fail) ---")
try:
    result = predictor.predict({"Age (yrs)": 25, "Cycle(R/I)": 2})
    print("ERROR: Should have raised ValueError")
except ValueError as e:
    print(f"✓ Correctly raised ValueError:")
    print(f"  {e}")

print("\n--- Test 2: All features provided (should work) ---")
full_features = {
    "Age (yrs)": 25, "Blood Group": 11, "Pulse rate(bpm)": 72,
    "Hb(g/dl)": 12.5, "Cycle(R/I)": 2, "Cycle length(days)": 28,
    "Marraige Status (Yrs)": 0, "I   beta-HCG(mIU/mL)": 2,
    "II    beta-HCG(mIU/mL)": 180, "FSH(mIU/mL)": 5.7,
    "Waist:Hip Ratio": 0.88, "TSH (mIU/L)": 2.0, "PRL(ng/mL)": 21.87,
    "Vit D3 (ng/mL)": 16.9, "PRG(ng/mL)": 0.25, "RBS(mg/dl)": 110,
    "Weight gain(Y/N)": 0, "hair growth(Y/N)": 0, "Skin darkening (Y/N)": 0,
    "Hair loss(Y/N)": 0, "Reg.Exercise(Y/N)": 1, "Follicle No. (L)": 8,
    "Follicle No. (R)": 8,
}
try:
    result = predictor.predict(full_features)
    print(f"✓ Prediction: {result['probability_pcos']:.1%} PCOS | {result['risk_level']} risk")
except Exception as e:
    print(f"ERROR: {e}")

print("\n--- Test 3: With symptom enrichment (should fill binary features) ---")
from backend.symptoms import store as symptom_store

# Check what enrichment provides
symptom_feats = symptom_store.get_latest_symptoms_for_ml(3)
print(f"Symptom features available: {list(symptom_feats.keys())}")

# Clinical base (17 features) + enrichment should cover all 23
clinical_base = {
    "Age (yrs)": 26, "Blood Group": 11, "Pulse rate(bpm)": 72,
    "Hb(g/dl)": 12.5, "Cycle length(days)": 35,
    "Marraige Status (Yrs)": 0, "I   beta-HCG(mIU/mL)": 2,
    "II    beta-HCG(mIU/mL)": 180, "FSH(mIU/mL)": 5.7,
    "Waist:Hip Ratio": 0.88, "TSH (mIU/L)": 2.0, "PRL(ng/mL)": 21.87,
    "Vit D3 (ng/mL)": 16.9, "PRG(ng/mL)": 0.25, "RBS(mg/dl)": 110,
    "Follicle No. (L)": 8, "Follicle No. (R)": 8,
}
print(f"Clinical base has {len(clinical_base)} features")
enriched = predictor.enrich_from_symptoms(3, clinical_base)
print(f"After enrichment: {len(enriched)} features")

try:
    result = predictor.predict(enriched)
    print(f"✓ Prediction: {result['probability_pcos']:.1%} PCOS | {result['risk_level']} risk")
except Exception as e:
    print(f"Missing after enrichment: {e}")