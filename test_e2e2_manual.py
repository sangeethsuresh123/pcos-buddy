import subprocess
import time
import requests

# Start backend
env = subprocess.os.environ.copy()
env['PYTHONPATH'] = '/home/sangeethsuresh/projects/chatbot/backend/ml'

proc = subprocess.Popen(
    ['/home/sangeethsuresh/projects/chatbot/venv/bin/python', '-m', 'backend.app'],
    cwd='/home/sangeethsuresh/projects/chatbot',
    env=env,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

time.sleep(5)

# Replicate test_e2e2.sh exactly
COOKIES = {}

# Login
login_resp = requests.post(
    'http://localhost:8000/api/auth/login',
    json={"email": "test@test.com", "password": "testpassword123"}
)
print(f"Login: {login_resp.status_code} - {login_resp.text}")
COOKIES.update(login_resp.cookies)

# Create symptom entry with high symptoms
symptom_resp = requests.post(
    'http://localhost:8000/api/symptoms/entries',
    json={"date":"2026-10-18","period_flow":3,"period_day":2,"abdominal_pain":7,"fatigue":8,"bloating":8,"hair_loss":6,"hirsutism":5,"skin_darkening":5,"mood_swings":6,"exercise_minutes":180,"sleep_hours":6},
    cookies=COOKIES
)
print(f"Symptom entry: {symptom_resp.status_code} - {symptom_resp.text}")

# Get ML features from symptoms
ml_features = requests.get(
    'http://localhost:8000/api/symptoms/ml-features',
    cookies=COOKIES
)
print(f"ML features: {ml_features.status_code} - {ml_features.text}")

# Test ML prediction with symptom enrichment - exact same as test_e2e2.sh
predict_resp = requests.post(
    'http://localhost:8000/api/ml/predict',
    json={
        "Age (yrs)": 25,
        "Blood Group": 11,
        "Pulse rate(bpm)": 72,
        "Hb(g/dl)": 12.5,
        "Cycle(R/I)": 2,
        "Cycle length(days)": 28,
        "Marraige Status (Yrs)": 0,
        "I   beta-HCG(mIU/mL)": 2,
        "II    beta-HCG(mIU/mL)": 180,
        "FSH(mIU/mL)": 5.7,
        "Waist:Hip Ratio": 0.88,
        "TSH (mIU/L)": 2,
        "PRL(ng/mL)": 22,
        "Vit D3 (ng/mL)": 20,
        "PRG(ng/mL)": 0.5,
        "RBS(mg/dl)": 100,
        "Follicle No. (L)": 8,
        "Follicle No. (R)": 8
    },
    cookies=COOKIES
)
print(f"Predict: {predict_resp.status_code} - {predict_resp.text}")

proc.terminate()