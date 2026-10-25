"""Test PCOS likelihood predictions across various clinical profiles."""
import sys
from pathlib import Path

# Setup path like the predictor does
PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_ML = PROJECT_ROOT / "backend" / "ml"
if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

from backend.ml.predictor import PCOSPredictor

predictor = PCOSPredictor()
predictor.load()

print(f"Model loaded: {predictor.is_loaded}")
print(f"Number of models: {len(predictor.models)}")
print(f"Feature count: {len(predictor.feature_names)}")
print(f"Model weights: {predictor.model_weights}")
print()

# Test cases: (description, features, expected_risk_range)
test_cases = [
    # Low risk - healthy baseline
    ("Healthy baseline (25yo, regular cycles, normal labs)", {
        "Age (yrs)": 25,
        "Blood Group": 11,
        "Pulse rate(bpm)": 72,
        "Hb(g/dl)": 12.5,
        "Cycle(R/I)": 4,  # Regular
        "Cycle length(days)": 28,
        "Marraige Status (Yrs)": 0,
        "I   beta-HCG(mIU/mL)": 2,
        "II    beta-HCG(mIU/mL)": 180,
        "FSH(mIU/mL)": 5.7,
        "Waist:Hip Ratio": 0.75,
        "TSH (mIU/L)": 2.0,
        "PRL(ng/mL)": 20,
        "Vit D3 (ng/mL)": 30,
        "PRG(ng/mL)": 1.0,
        "RBS(mg/dl)": 85,
        "Weight gain(Y/N)": 0,
        "hair growth(Y/N)": 0,
        "Skin darkening (Y/N)": 0,
        "Hair loss(Y/N)": 0,
        "Reg.Exercise(Y/N)": 1,
        "Follicle No. (L)": 6,
        "Follicle No. (R)": 6,
    }, "low"),

    # Moderate risk - some concerning features
    ("Irregular cycles + high follicles", {
        "Age (yrs)": 27,
        "Blood Group": 11,
        "Pulse rate(bpm)": 75,
        "Hb(g/dl)": 11.8,
        "Cycle(R/I)": 2,  # Irregular
        "Cycle length(days)": 45,
        "Marraige Status (Yrs)": 2,
        "I   beta-HCG(mIU/mL)": 1.5,
        "II    beta-HCG(mIU/mL)": 150,
        "FSH(mIU/mL)": 6.2,
        "Waist:Hip Ratio": 0.85,
        "TSH (mIU/L)": 3.5,
        "PRL(ng/mL)": 25,
        "Vit D3 (ng/mL)": 18,  # Low
        "PRG(ng/mL)": 0.8,
        "RBS(mg/dl)": 95,
        "Weight gain(Y/N)": 0,
        "hair growth(Y/N)": 0,
        "Skin darkening (Y/N)": 0,
        "Hair loss(Y/N)": 0,
        "Reg.Exercise(Y/N)": 1,
        "Follicle No. (L)": 14,  # High
        "Follicle No. (R)": 12,  # High
    }, "moderate"),

    # High risk - classic PCOS presentation
    ("Classic PCOS: irregular, high androgens, insulin resistance", {
        "Age (yrs)": 24,
        "Blood Group": 11,
        "Pulse rate(bpm)": 78,
        "Hb(g/dl)": 11.2,
        "Cycle(R/I)": 1,  # Very irregular
        "Cycle length(days)": 60,
        "Marraige Status (Yrs)": 0,
        "I   beta-HCG(mIU/mL)": 1.2,
        "II    beta-HCG(mIU/mL)": 120,
        "FSH(mIU/mL)": 4.5,
        "Waist:Hip Ratio": 0.92,
        "TSH (mIU/L)": 4.0,
        "PRL(ng/mL)": 28,
        "Vit D3 (ng/mL)": 12,  # Deficient
        "PRG(ng/mL)": 0.5,
        "RBS(mg/dl)": 115,  # Pre-diabetic
        "Weight gain(Y/N)": 1,
        "hair growth(Y/N)": 1,  # Hirsutism
        "Skin darkening (Y/N)": 1,  # Acanthosis
        "Hair loss(Y/N)": 1,
        "Reg.Exercise(Y/N)": 0,
        "Follicle No. (L)": 18,
        "Follicle No. (R)": 16,
    }, "high"),

    # Very high risk - all markers positive
    ("Severe PCOS: all markers positive", {
        "Age (yrs)": 28,
        "Blood Group": 11,
        "Pulse rate(bpm)": 82,
        "Hb(g/dl)": 10.8,
        "Cycle(R/I)": 1,
        "Cycle length(days)": 90,
        "Marraige Status (Yrs)": 3,
        "I   beta-HCG(mIU/mL)": 1.0,
        "II    beta-HCG(mIU/mL)": 100,
        "FSH(mIU/mL)": 3.8,
        "Waist:Hip Ratio": 0.95,
        "TSH (mIU/L)": 5.0,
        "PRL(ng/mL)": 30,
        "Vit D3 (ng/mL)": 8,
        "PRG(ng/mL)": 0.3,
        "RBS(mg/dl)": 140,
        "Weight gain(Y/N)": 1,
        "hair growth(Y/N)": 1,
        "Skin darkening (Y/N)": 1,
        "Hair loss(Y/N)": 1,
        "Reg.Exercise(Y/N)": 0,
        "Follicle No. (L)": 22,
        "Follicle No. (R)": 20,
    }, "high"),
]

for desc, features, expected in test_cases:
    result = predictor.predict(features)
    prob = result['probability_pcos']
    risk = result['risk_level']
    status = "✓" if risk == expected else "✗"
    print(f"{status} {desc}")
    print(f"    PCOS Probability: {prob:.1%} | Risk: {risk} (expected: {expected})")
    print()

# Test with symptom enrichment
print("=" * 60)
print("Testing with symptom enrichment (high symptoms logged):")
print("=" * 60)

# First create a user with high symptoms
from backend.symptoms import store as symptom_store

# Check if we can get symptom features
symptom_feats = symptom_store.get_latest_symptoms_for_ml(3)
print(f"Symptom features for user 3: {symptom_feats}")

# Test with minimal clinical features + symptom enrichment
base_features = {"Age (yrs)": 26}
enriched = predictor.enrich_from_symptoms(3, base_features)
print(f"Enriched features: {enriched}")

result = predictor.predict(enriched)
print(f"Prediction with symptom enrichment: {result['probability_pcos']:.1%} PCOS | {result['risk_level']} risk")