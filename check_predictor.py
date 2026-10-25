from backend.ml.predictor import get_predictor
p = get_predictor()
print('Loaded:', p.is_loaded, 'Models:', len(p.models))