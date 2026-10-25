"""
Home-based PCOS Predictor using GradientBoosting model trained on home-based questionnaire data.
Uses 15 features from patient-reported symptoms and basic demographics.
"""
import pickle
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[2]
HOME_MODEL_DIR = PROJECT_ROOT / "home-based-model"
HOME_MODEL_PATH = HOME_MODEL_DIR / "smote_model.pkl"
HOME_SCALER_PATH = HOME_MODEL_DIR / "smote_scaler.pkl"
HOME_FEATURES_PATH = HOME_MODEL_DIR / "features.pkl"


class HomePCOSPredictor:
    """Home-based PCOS Predictor using GradientBoosting on questionnaire data."""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names: list[str] = []
        self.is_loaded = False

    def load(self) -> bool:
        """Load the saved home-based model artifacts."""
        try:
            with open(HOME_MODEL_PATH, "rb") as f:
                self.model = pickle.load(f)
            with open(HOME_SCALER_PATH, "rb") as f:
                self.scaler = pickle.load(f)
            with open(HOME_FEATURES_PATH, "rb") as f:
                self.feature_names = pickle.load(f)
            self.is_loaded = True
            return True
        except Exception as e:
            print(f"Failed to load home predictor: {e}")
            return False

    def save(self):
        """Save model artifacts."""
        HOME_MODEL_DIR.mkdir(parents=True, exist_ok=True)
        with open(HOME_MODEL_PATH, "wb") as f:
            pickle.dump(self.model, f)
        with open(HOME_SCALER_PATH, "wb") as f:
            pickle.dump(self.scaler, f)
        with open(HOME_FEATURES_PATH, "wb") as f:
            pickle.dump(self.feature_names, f)

    def train(self) -> dict:
        """Training is done via train_home_model.py script."""
        raise NotImplementedError(
            "Training is done via train_home_model.py script. "
            "Run: python train_home_model.py"
        )

    def predict(self, features: dict) -> dict:
        if not self.is_loaded:
            raise RuntimeError("Home model not loaded. Run train_home_model.py first.")

        # Build input array in correct feature order
        feature_values = []
        for fname in self.feature_names:
            val = features.get(fname, 0)
            feature_values.append(float(val))

        X = np.array(feature_values).reshape(1, -1)
        X_scaled = self.scaler.transform(X)

        prediction = int(self.model.predict(X_scaled)[0])
        probability = self.model.predict_proba(X_scaled)[0]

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
            "model_type": "Home-based GradientBoosting (Questionnaire)",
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

        # Cycle regularity
        periods_regular = features.get("periods_regular", 1)
        period_freq = features.get("period_freq_months", 1)
        if periods_regular == 0 or period_freq > 1:
            recs.append("Irregular periods are a common sign of PCOS — keep a cycle diary and discuss with your doctor.")

        # Weight gain
        if features.get("weight_gain", 0) == 1:
            recs.append("Unexplained weight gain is associated with PCOS — gradual weight loss (5-10%) can improve symptoms.")

        # Hirsutism / hair growth
        if features.get("hair_growth", 0) == 1:
            recs.append("Excess facial/body hair (hirsutism) may indicate hormonal imbalance — discuss with your doctor.")

        # Skin darkening
        if features.get("skin_darkening", 0) == 1:
            recs.append("Skin darkening (acanthosis nigricans) can indicate insulin resistance — consider glucose testing.")

        # Hair loss
        if features.get("hair_loss", 0) == 1:
            recs.append("Hair loss/thinning can be distressing — a dermatologist can help alongside hormonal treatment.")

        # Acne
        if features.get("acne", 0) == 1:
            recs.append("Persistent acne, especially along jawline, may indicate hormonal imbalance.")

        # Exercise
        if features.get("exercise", 0) == 0:
            recs.append("Regular exercise (150 min/week aerobic + resistance) improves insulin sensitivity.")

        # Fast food
        if features.get("fast_food", 0) == 1:
            recs.append("Frequent fast food consumption worsens insulin resistance — consider a low-glycemic diet.")

        # Mood swings
        if features.get("mood_swings", 0) == 1:
            recs.append("Mood swings are common in PCOS — consider discussing mental health support with your provider.")

        # Period length
        period_len = features.get("period_length_days", 0)
        if period_len > 7:
            recs.append("Prolonged periods (>7 days) may indicate hormonal issues — track and discuss with doctor.")

        # Blood group (if ABO typing shows correlation)
        # blood_group = features.get("blood_group", 0)  # numeric encoding

        if not recs:
            recs.append("Continue maintaining a healthy lifestyle. Regular check-ups are recommended.")

        return recs

    @staticmethod
    def _fit_scaler(X_train: np.ndarray):
        scaler = StandardScaler()
        scaler.fit(np.asarray(X_train, dtype=float))
        return scaler


_home_predictor: HomePCOSPredictor | None = None


def get_home_predictor() -> HomePCOSPredictor:
    global _home_predictor
    if _home_predictor is None:
        _home_predictor = HomePCOSPredictor()
        _home_predictor.load()
    return _home_predictor