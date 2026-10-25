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

# Test home-based prediction - low risk
home_resp = requests.post(
    'http://localhost:8000/api/ml/predict-home',
    json={
        "age": 25,
        "weight_kg": 55,
        "height_cm": 160,
        "blood_group": "A+",
        "period_freq_months": 1,
        "weight_gain": 0,
        "hair_growth": 0,
        "skin_darkening": 0,
        "hair_loss": 0,
        "acne": 0,
        "fast_food": 0,
        "exercise": 1,
        "mood_swings": 0,
        "periods_regular": 1,
        "period_length_days": 5
    },
    cookies=COOKIES
)
print(f"Home predict (low risk): {home_resp.status_code} - {home_resp.text}")

proc.terminate()