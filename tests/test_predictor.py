import pytest
from backend.ml.predictor import PCOSPredictor


# Clinical predictor feature names (from PCOS_Predictor saved_pipeline)
CLINICAL_FEATURES = [
    "Age (yrs)", "Blood Group", "Pulse rate(bpm)", "Hb(g/dl)", "Cycle(R/I)",
    "Cycle length(days)", "Marraige Status (Yrs)", "I   beta-HCG(mIU/mL)",
    "II    beta-HCG(mIU/mL)", "FSH(mIU/mL)", "Waist:Hip Ratio", "TSH (mIU/L)",
    "PRL(ng/mL)", "Vit D3 (ng/mL)", "PRG(ng/mL)", "RBS(mg/dl)",
    "Weight gain(Y/N)", "hair growth(Y/N)", "Skin darkening (Y/N)",
    "Hair loss(Y/N)", "Reg.Exercise(Y/N)", "Follicle No. (L)", "Follicle No. (R)"
]


def test_predictor_starts_unloaded():
    predictor = PCOSPredictor()
    assert predictor.is_loaded is False
    assert predictor.model is None
    assert predictor.scaler is None


def test_load_returns_false_when_artifacts_missing(monkeypatch, tmp_path):
    """Test that load() returns False when saved_pipeline doesn't exist."""
    from backend.ml import predictor as predictor_module
    
    # Point to non-existent path
    monkeypatch.setattr(predictor_module, "PCOS_PREDICTOR_PATH", tmp_path / "nonexistent")
    
    predictor = PCOSPredictor()
    assert predictor.load() is False
    assert predictor.is_loaded is False


def test_predict_requires_loaded_model():
    predictor = PCOSPredictor()
    with pytest.raises(RuntimeError, match="not loaded"):
        predictor.predict({})


def test_predict_returns_expected_shape(monkeypatch):
    """Test prediction with mocked loaded model."""
    from backend.ml import predictor as predictor_module
    
    # This test requires the actual saved_pipeline to exist
    # Skip if not available
    import os
    if not os.path.exists(predictor_module.PCOS_PREDICTOR_PATH / "cleaner.pkl"):
        pytest.skip("PCOS_Predictor saved_pipeline not available")
    
    predictor = PCOSPredictor()
    predictor.load()
    
    if not predictor.is_loaded:
        pytest.skip("Could not load clinical predictor")
    
    # Create sample features with all required clinical features
    sample_features = {feat: 0 for feat in CLINICAL_FEATURES}
    sample_features.update({
        "Age (yrs)": 28,
        "Blood Group": 11,
        "Pulse rate(bpm)": 72,
        "Hb(g/dl)": 12.5,
        "Cycle(R/I)": 4,
        "Cycle length(days)": 35,
        "Marraige Status (Yrs)": 3,
        "I   beta-HCG(mIU/mL)": 1.99,
        "II    beta-HCG(mIU/mL)": 181.23,
        "FSH(mIU/mL)": 5.71,
        "Waist:Hip Ratio": 0.88,
        "TSH (mIU/L)": 2.0,
        "PRL(ng/mL)": 21.87,
        "Vit D3 (ng/mL)": 16.9,
        "PRG(ng/mL)": 0.25,
        "RBS(mg/dl)": 110,
        "Weight gain(Y/N)": 1,
        "hair growth(Y/N)": 0,
        "Skin darkening (Y/N)": 1,
        "Hair loss(Y/N)": 1,
        "Reg.Exercise(Y/N)": 0,
        "Follicle No. (L)": 11,
        "Follicle No. (R)": 9,
    })
    
    result = predictor.predict(sample_features)
    
    assert set(result) == {
        "prediction",
        "diagnosis",
        "probability_pcos",
        "probability_no_pcos",
        "risk_level",
        "model_type",
        "recommendations",
    }
    assert result["prediction"] in (0, 1)
    assert result["diagnosis"] in ("Likely PCOS", "Unlikely PCOS")
    assert 0.0 <= result["probability_pcos"] <= 1.0
    assert abs(result["probability_pcos"] + result["probability_no_pcos"] - 1.0) < 0.01
    assert result["risk_level"] in ("low", "moderate", "high")
    assert isinstance(result["recommendations"], list)
    assert result["recommendations"]
    assert result["model_type"] == "Clinical DL Ensemble (PCOS_Predictor)"


def test_predict_requires_all_features(monkeypatch):
    """Test prediction requires all 23 features."""
    from backend.ml import predictor as predictor_module
    from backend.ml.predictor import PCOSPredictor
    
    import os
    if not os.path.exists(predictor_module.PCOS_PREDICTOR_PATH / "cleaner.pkl"):
        pytest.skip("PCOS_Predictor saved_pipeline not available")
    
    predictor = PCOSPredictor()
    predictor.load()
    
    if not predictor.is_loaded:
        pytest.skip("Could not load clinical predictor")
    
    # Only provide a few features - should raise ValueError
    with pytest.raises(ValueError, match="Missing required clinical features"):
        predictor.predict({"Age (yrs)": 30})
    
    # Provide all features - should work
    full_features = {fname: 0 for fname in predictor.feature_names}
    full_features.update({
        "Age (yrs)": 30,
        "Blood Group": 11,
        "Pulse rate(bpm)": 72,
        "Hb(g/dl)": 12.5,
        "Cycle(R/I)": 4,
        "Cycle length(days)": 28,
        "Marraige Status (Yrs)": 0,
        "I   beta-HCG(mIU/mL)": 2,
        "II    beta-HCG(mIU/mL)": 180,
        "FSH(mIU/mL)": 5.7,
        "Waist:Hip Ratio": 0.88,
        "TSH (mIU/L)": 2.0,
        "PRL(ng/mL)": 21.87,
        "Vit D3 (ng/mL)": 16.9,
        "PRG(ng/mL)": 0.25,
        "RBS(mg/dl)": 110,
        "Weight gain(Y/N)": 0,
        "hair growth(Y/N)": 0,
        "Skin darkening (Y/N)": 0,
        "Hair loss(Y/N)": 0,
        "Reg.Exercise(Y/N)": 1,
        "Follicle No. (L)": 8,
        "Follicle No. (R)": 8,
    })
    result = predictor.predict(full_features)
    assert "prediction" in result
    assert result["risk_level"] in ("low", "moderate", "high")


def test_high_risk_recommendations_advise_gynecologist():
    predictor = PCOSPredictor()
    features = {
        "Cycle(R/I)": 1,
        "RBS(mg/dl)": 140,
        "Vit D3 (ng/mL)": 12,
        "Follicle No. (L)": 14,
        "Weight gain(Y/N)": 1,
        "Reg.Exercise(Y/N)": 0,
        "hair growth(Y/N)": 1,
    }
    recs = predictor._get_recommendations("high", features)

    assert any("gynecologist" in r.lower() for r in recs)
    assert any("blood work" in r.lower() for r in recs)


def test_low_risk_recommendations_default_to_lifestyle():
    predictor = PCOSPredictor()
    recs = predictor._get_recommendations("low", {})

    assert any("healthy lifestyle" in r.lower() for r in recs)


def test_enrich_from_symptoms(monkeypatch):
    """Test symptom enrichment."""
    from backend.symptoms import store as symptom_store
    from backend.ml import predictor as predictor_module
    
    import os
    if not os.path.exists(predictor_module.PCOS_PREDICTOR_PATH / "cleaner.pkl"):
        pytest.skip("PCOS_Predictor saved_pipeline not available")
    
    predictor = PCOSPredictor()
    predictor.load()
    
    if not predictor.is_loaded:
        pytest.skip("Could not load clinical predictor")
    
    # Mock the symptom store
    def mock_get_latest(user_id):
        return {"Weight gain(Y/N)": 1, "hair growth(Y/N)": 1}
    
    monkeypatch.setattr(symptom_store, "get_latest_symptoms_for_ml", mock_get_latest)
    
    features = {"Age (yrs)": 25}
    enriched = predictor.enrich_from_symptoms(1, features)
    
    assert enriched["Weight gain(Y/N)"] == 1
    assert enriched["hair growth(Y/N)"] == 1
    assert enriched["Age (yrs)"] == 25