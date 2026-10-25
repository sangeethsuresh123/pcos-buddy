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

# Login first
login_resp = requests.post(
    'http://localhost:8000/api/auth/login',
    json={"email": "test@test.com", "password": "testpassword123"}
)
print(f"Login: {login_resp.status_code}")
COOKIES = login_resp.cookies

# Test home-based prediction
home_resp = requests.post(
    'http://localhost:8000/api/ml/predict-home',
    json={
        "age": 28,
        "weight_kg": 75,
        "height_cm": 165,
        "blood_group": "O+",
        "period_freq_months": 2,
        "weight_gain": 1,
        "hair_growth": 1,
        "skin_darkening": 1,
        "hair_loss": 1,
        "acne": 1,
        "fast_food": 1,
        "exercise": 0,
        "mood_swings": 1,
        "periods_regular": 0,
        "period_length_days": 7
    },
    cookies=COOKIES
)
print(f"Home predict: {home_resp.status_code} - {home_resp.text}")

# Also test with numeric blood_group
home_resp2 = requests.post(
    'http://localhost:8000/api/ml/predict-home',
    json={
        "age": 28,
        "weight_kg": 75,
        "height_cm": 165,
        "blood_group": 15,
        "period_freq_months": 2,
        "weight_gain": 1,
        "hair_growth": 1,
        "skin_darkening": 1,
        "hair_loss": 1,
        "acne": 1,
        "fast_food": 1,
        "exercise": 0,
        "mood_swings": 1,
        "periods_regular": 0,
        "period_length_days": 7
    },
    cookies=COOKIES
)
print(f"Home predict (numeric): {home_resp2.status_code} - {home_resp2.text}")

proc.terminate()