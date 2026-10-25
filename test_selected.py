"""Test with only the 13 GA-selected features."""
import sys
from pathlib import Path

# Fix: point to chatbot project
CHATBOT_ROOT = Path(__file__).resolve().parent
LOCAL_ML = CHATBOT_ROOT / "backend" / "ml"
if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

import pickle

# Load selected features
with open(LOCAL_ML / "saved_pipeline" / "selected_features.pkl", "rb") as f:
    sel = pickle.load(f)

print("Selected features (from GA):")
for i, name in enumerate(sel['names']):
    print(f"  {i}: {name}")

print(f"\nTotal: {len(sel['names'])} features")

from backend.ml.predictor import PCOSPredictor

predictor = PCOSPredictor()
predictor.load()

# Test with ONLY selected features (others = 0)
def make_selected_only(overrides=None):
    # Start with all zeros
    base = {name: 0 for name in predictor.feature_names}
    # Set selected features to reasonable values
    selected_defaults = {
        "Age (yrs)": 27,
        "Cycle(R/I)": 4,
        "II    beta-HCG(mIU/mL)": 180,
        "FSH(mIU/mL)": 6.0,
        "RBS(mg/dl)": 90,
        "Weight gain(Y/N)": 0,
        "Hair loss(Y/N)": 0,
        "Follicle No. (L)": 8,
        "Follicle No. (R)": 8,
        "Avg. F size (L) (mm)": 0,  # Not in our 23
        "Endometrium (mm)": 0,  # Not in our 23
        "Pulse rate(bpm)": 75,
        "BMI": 0,  # Not in our 23
        "FSH/LH": 0,  # Not in our 23
    }
    base.update(selected_defaults)
    if overrides:
        base.update(overrides)
    return base

print("\n" + "=" * 60)
print("Testing with SELECTED features only (others=0):")
print("=" * 60)

test_cases = [
    ("Healthy (regular, normal follicles)", make_selected_only({
        "Cycle(R/I)": 4,
        "Follicle No. (L)": 6,
        "Follicle No. (R)": 6,
    }), "low"),
    
    ("Irregular + high follicles", make_selected_only({
        "Cycle(R/I)": 2,
        "Follicle No. (L)": 14,
        "Follicle No. (R)": 12,
    }), "moderate"),
    
    ("Classic PCOS (irregular + follicles + weight + hair loss + insulin)", make_selected_only({
        "Cycle(R/I)": 1,
        "Follicle No. (L)": 18,
        "Follicle No. (R)": 16,
        "Weight gain(Y/N)": 1,
        "Hair loss(Y/N)": 1,
        "RBS(mg/dl)": 115,
    }), "high"),
    
    ("Severe PCOS (all binary=1)", make_selected_only({
        "Cycle(R/I)": 1,
        "Follicle No. (L)": 22,
        "Follicle No. (R)": 20,
        "Weight gain(Y/N)": 1,
        "Hair loss(Y/N)": 1,
        "RBS(mg/dl)": 140,
    }), "high"),
]

for desc, features, expected in test_cases:
    result = predictor.predict(features)
    prob = result['probability_pcos']
    risk = result['risk_level']
    status = "✓" if risk == expected else ("~" if expected in ["low", "moderate"] and risk in ["low", "moderate"] else "✗")
    print(f"{status} {desc}")
    print(f"    PCOS: {prob:.1%} | Risk: {risk} (exp: {expected})")

# Now test: what happens if we only pass selected features to predict?
# The cleaner expects all 23, so we need to see what it does with missing ones
print("\n" + "=" * 60)
print("Direct test: what does cleaner output for selected-only input?")
print("=" * 60)

import pandas as pd
import numpy as np

# Create input with only selected features non-zero
test_input = make_selected_only({"Cycle(R/I)": 1, "Follicle No. (L)": 18, "Follicle No. (R)": 16, "Weight gain(Y/N)": 1, "Hair loss(Y/N)": 1, "RBS(mg/dl)": 115})
df = pd.DataFrame([test_input])
print(f"Input shape: {df.shape}")
print(f"Non-zero inputs: {[(k,v) for k,v in test_input.items() if v != 0]}")

X_clean = predictor.cleaner.transform_pipeline(df)
print(f"Cleaned shape: {X_clean.shape}")
print(f"Cleaned non-zero: {[(X_clean.columns[i], X_clean.iloc[0,i]) for i in range(X_clean.shape[1]) if X_clean.iloc[0,i] != 0]}")