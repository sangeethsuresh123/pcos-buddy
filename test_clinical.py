from backend.ml.clinical_predictor import get_clinical_predictor
p = get_clinical_predictor()
print('Loaded:', p.is_loaded)
print('Features:', p.feature_names)
print('Weights:', p.model_weights)
print('Models:', len(p.models))