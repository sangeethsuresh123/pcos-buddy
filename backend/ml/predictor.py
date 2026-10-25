"""
PCOS Predictor - Clinical Deep Learning Ensemble from PCOS_Predictor project.
Uses 2 Keras MLP models with LogitBoost ensemble weights (~91% accuracy).
Self-contained: all model artifacts bundled in backend/ml/saved_pipeline/
"""
import sys
from pathlib import Path

# Add local ml directory to sys.path BEFORE ANY other imports
# This is needed because cleaner.pkl contains pickled DataCleaner which imports from modules.*
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOCAL_ML = PROJECT_ROOT / "backend" / "ml"
LOCAL_SAVED_PIPELINE = LOCAL_ML / "saved_pipeline"

if str(LOCAL_ML) not in sys.path:
    sys.path.insert(0, str(LOCAL_ML))

import pickle
from typing import Optional

import numpy as np
import pandas as pd
from tensorflow import keras

from backend.symptoms import store as symptom_store

PCOS_PREDICTOR_PATH = LOCAL_SAVED_PIPELINE

# Backward compatibility for tests
MODEL_DIR = Path(__file__).parent / "models"
MODEL_PATH = MODEL_DIR / "pcos_model.pkl"
SCALER_PATH = MODEL_DIR / "pcos_scaler.pkl"
FEATURES_PATH = MODEL_DIR / "pcos_features.pkl"
TRAIN_DATA_PATH = PROJECT_ROOT / "dataset" / "train.csv"
TEST_DATA_PATH = PROJECT_ROOT / "dataset" / "test.csv"


class PCOSPredictor:
    """Clinical PCOS Predictor using Keras ensemble from PCOS_Predictor project."""
    
    def __init__(self):
        self.cleaner = None
        self.feature_names: list[str] = []
        self.model_weights: list[float] = []
        self.models: list[keras.Model] = []
        self.is_loaded = False
        
        # Backward compatibility
        self.model = None
        self.scaler = None

    def load(self) -> bool:
        """Load the saved clinical pipeline."""
        try:
            # Load cleaner
            with open(PCOS_PREDICTOR_PATH / "cleaner.pkl", "rb") as f:
                self.cleaner = pickle.load(f)

            # Load feature names
            with open(PCOS_PREDICTOR_PATH / "selected_features.pkl", "rb") as f:
                feat_data = pickle.load(f)
                self.feature_names = feat_data['names']

            # Load model weights
            with open(PCOS_PREDICTOR_PATH / "model_weights.pkl", "rb") as f:
                self.model_weights = pickle.load(f)

            # Load Keras models
            self.models = []
            for i in range(len(self.model_weights)):
                model_path = PCOS_PREDICTOR_PATH / f"Config_{i+1}.keras"
                model = keras.models.load_model(model_path)
                self.models.append(model)

            self.is_loaded = True
            # Backward compat
            self.model = self.models[0] if self.models else None
            self.scaler = self.cleaner.scaler if self.cleaner else None
            return True
        except Exception as e:
            print(f"Failed to load clinical predictor: {e}")
            return False

    def save(self):
        """Not needed - models are saved separately by PCOS_Predictor."""
        pass

    def train(self) -> dict:
        """Training is done in PCOS_Predictor project. Run save_pipeline.py there."""
        raise NotImplementedError(
            "Training is done in PCOS_Predictor project. "
            "Run: cd ../PCOS_Predictor && python save_pipeline.py"
        )

    def predict(self, features: dict) -> dict:
        if not self.is_loaded:
            raise RuntimeError(
                "Clinical model not loaded. Ensure PCOS_Predictor/saved_pipeline exists. "
                "Run: cd ../PCOS_Predictor && python save_pipeline.py"
            )

        # Validate all required features are provided
        missing = [fname for fname in self.feature_names if fname not in features]
        if missing:
            raise ValueError(
                f"Missing required clinical features: {', '.join(missing)}. "
                f"All {len(self.feature_names)} features must be provided. "
                f"Use symptom enrichment (use_symptoms=true) for binary features, "
                f"or provide realistic values for clinical features."
            )

        # Build input array in correct feature order
        feature_values = []
        for fname in self.feature_names:
            val = features[fname]  # Direct access - validation ensures it exists
            feature_values.append(float(val))

        X = pd.DataFrame([feature_values], columns=self.feature_names)

        # Apply cleaning pipeline (impute, encode, scale)
        X_clean = self.cleaner.transform_pipeline(X)
        X_array = X_clean.values.astype(np.float32)

        # Get predictions from each model
        ensemble_proba = np.zeros((1, 2))  # binary classification
        for model, weight in zip(self.models, self.model_weights):
            model_proba = model.predict(X_array, verbose=0)
            # Convert to 2-class probability format
            proba_2d = np.column_stack([1 - model_proba.flatten(), model_proba.flatten()])
            ensemble_proba += weight * proba_2d

        probability = ensemble_proba[0]
        prediction = int(probability[1] > 0.5)

        risk_level = "low"
        if probability[1] > 0.7:
            risk_level = "high"
        elif probability[1] > 0.4:
            risk_level = "moderate"

        return {
            "prediction": prediction,
            "diagnosis": "Likely PCOS" if prediction == 1 else "Unlikely PCOS",
            "probability_pcos": round(float(probability[1]), 4),
            "probability_no_pcos": round(float(probability[0]), 4),
            "risk_level": risk_level,
            "model_type": "Clinical DL Ensemble (PCOS_Predictor)",
            "recommendations": self._get_recommendations(risk_level, features),
        }

    def _get_recommendations(self, risk_level: str, features: dict) -> list[str]:
        recs = []

        if risk_level == "high":
            recs.append("Consult a gynecologist or endocrinologist for a comprehensive evaluation.")
            recs.append("Get blood work done: hormone panel, fasting glucose, insulin, and lipid profile.")
        elif risk_level == "moderate":
            recs.append("Consider scheduling a check-up with your healthcare provider.")
            recs.append("Track your menstrual cycle and note any irregularities.")

        cycle = features.get("Cycle(R/I)", 0)
        cycle_len = features.get("Cycle length(days)", 0)
        if cycle == 1 or 0 < cycle_len < 21 or cycle_len > 35:
            recs.append("Irregular or long cycles are common in PCOS — keep a cycle diary and discuss it with your doctor.")

        rbs = features.get("RBS(mg/dl)", 0)
        if rbs > 100:
            recs.append("Monitor blood sugar levels regularly and consider an anti-inflammatory, low-glycemic diet.")

        follicle_l = features.get("Follicle No. (L)", 0)
        follicle_r = features.get("Follicle No. (R)", 0)
        if follicle_l > 10 or follicle_r > 10:
            recs.append("Elevated follicle counts on the ovaries are consistent with PCOS — verify with your clinician.")

        vitd = features.get("Vit D3 (ng/mL)", 0)
        if 0 < vitd < 20:
            recs.append("Low vitamin D levels are common in PCOS — consider testing and supplementation with your provider.")

        weight_gain = features.get("Weight gain(Y/N)", 0)
        if weight_gain == 1:
            recs.append("Gradual weight loss (5-10% of body weight) through diet and exercise can improve symptoms.")

        if features.get("hair growth(Y/N)") == 1 or features.get("Skin darkening (Y/N)") == 1:
            recs.append("Hirsutism and skin changes may reflect hormonal imbalance — discuss management options with your doctor.")

        hair_loss = features.get("Hair loss(Y/N)", 0)
        if hair_loss == 1:
            recs.append("Hair loss can be distressing — a dermatologist can help address it alongside hormonal treatment.")

        if features.get("Reg.Exercise(Y/N)") == 0:
            recs.append("Regular exercise (aerobic + resistance) improves insulin sensitivity — aim for 150 minutes weekly.")

        if not recs:
            recs.append("Continue maintaining a healthy lifestyle. Regular check-ups are recommended.")

        return recs

    def enrich_from_symptoms(self, user_id: int, features: dict) -> dict:
        """Enrich features with latest symptom data for binary features."""
        enriched = features.copy()
        symptom_features = symptom_store.get_latest_symptoms_for_ml(user_id)
        for key, value in symptom_features.items():
            if key not in enriched or enriched[key] == 0:
                enriched[key] = value
        return enriched


_predictor: PCOSPredictor | None = None


def get_predictor() -> PCOSPredictor:
    global _predictor
    if _predictor is None:
        _predictor = PCOSPredictor()
        _predictor.load()
    return _predictor