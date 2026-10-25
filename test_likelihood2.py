"""Test PCOS likelihood predictions with ALL features provided."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_ML = PROJECT_ROOT / "backend" / "ml"
if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

from backend.ml.predictor import PCOSPredictor

predictor = PCOSPredictor()
predictor.load()

print(f"Model weights: {predictor.model_weights}")
print(f"Features: {predictor.feature_names}")
print()

# Test with ALL 23 features explicitly set
def make_full_features(overrides=None):
    base = {
        "Age (yrs)": 27,
        "Blood Group": 11,
        "Pulse rate(bpm)": 75,
        "Hb(g/dl)": 12.0,
        "Cycle(R/I)": 4,
        "Cycle length(days)": 28,
        "Marraige Status (Yrs)": 0,
        "I   beta-HCG(mIU/mL)": 2.0,
        "II    beta-HCG(mIU/mL)": 180,
        "FSH(mIU/mL)": 6.0,
        "Waist:Hip Ratio": 0.80,
        "TSH (mIU/L)": 2.5,
        "PRL(ng/mL)": 20,
        "Vit D3 (ng/mL)": 25,
        "PRG(ng/mL)": 1.0,
        "RBS(mg/dl)": 90,
        "Weight gain(Y/N)": 0,
        "hair growth(Y/N)": 0,
        "Skin darkening (Y/N)": 0,
        "Hair loss(Y/N)": 0,
        "Reg.Exercise(Y/N)": 1,
        "Follicle No. (L)": 8,
        "Follicle No. (R)": 8,
    }
    if overrides:
        base.update(overrides)
    return base

test_cases = [
    ("Healthy baseline", make_full_features(), "low"),
    
    ("Irregular cycles only", make_full_features({
        "Cycle(R/I)": 2,
        "Cycle length(days)": 45,
    }), "low"),
    
    ("Irregular + high follicles", make_full_features({
        "Cycle(R/I)": 2,
        "Cycle length(days)": 45,
        "Follicle No. (L)": 14,
        "Follicle No. (R)": 12,
    }), "moderate"),
    
    ("Irregular + high follicles + insulin resistance", make_full_features({
        "Cycle(R/I)": 2,
        "Cycle length(days)": 45,
        "Follicle No. (L)": 14,
        "Follicle No. (R)": 12,
        "RBS(mg/dl)": 110,
        "Weight gain(Y/N)": 1,
    }), "moderate"),
    
    ("Classic PCOS: irregular + androgens + insulin + follicles", make_full_features({
        "Cycle(R/I)": 1,
        "Cycle length(days)": 60,
        "Follicle No. (L)": 18,
        "Follicle No. (R)": 16,
        "RBS(mg/dl)": 115,
        "Weight gain(Y/N)": 1,
        "hair growth(Y/N)": 1,
        "Skin darkening (Y/N)": 1,
        "Hair loss(Y/N)": 1,
        "Reg.Exercise(Y/N)": 0,
        "Vit D3 (ng/mL)": 15,
    }), "high"),
    
    ("Severe: all markers", make_full_features({
        "Age (yrs)": 28,
        "Cycle(R/I)": 1,
        "Cycle length(days)": 90,
        "Follicle No. (L)": 22,
        "Follicle No. (R)": 20,
        "RBS(mg/dl)": 140,
        "Weight gain(Y/N)": 1,
        "hair growth(Y/N)": 1,
        "Skin darkening (Y/N)": 1,
        "Hair loss(Y/N)": 1,
        "Reg.Exercise(Y/N)": 0,
        "Vit D3 (ng/mL)": 8,
        "Waist:Hip Ratio": 0.95,
    }), "high"),
]

for desc, features, expected in test_cases:
    result = predictor.predict(features)
    prob = result['probability_pcos']
    risk = result['risk_level']
    status = "✓" if risk == expected else ("~" if expected in ["low", "moderate"] and risk in ["low", "moderate"] else "✗")
    print(f"{status} {desc}")
    print(f"    PCOS: {prob:.1%} | Risk: {risk} (exp: {expected})")

# Test symptom enrichment with FULL features
print("\n" + "=" * 60)
print("Symptom enrichment with full clinical features:")
print("=" * 60)

from backend.symptoms import store as symptom_store
symptom_feats = symptom_store.get_latest_symptoms_for_ml(3)
print(f"Symptom features: {symptom_feats}")

# Clinical base + symptom enrichment
clinical_base = make_full_features({
    "Age (yrs)": 26,
    "Cycle(R/I)": 2,
    "Cycle length(days)": 35,
})
enriched = predictor.enrich_from_symptoms(3, clinical_base)
print(f"Enriched keys: {list(enriched.keys())}")

result = predictor.predict(enriched)
print(f"Prediction: {result['probability_pcos']:.1%} PCOS | {result['risk_level']} risk")
print(f"Diagnosis: {result['diagnosis']}")