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

# Wait for server to start
time.sleep(5)

# Login first
login_resp = requests.post(
    'http://localhost:8000/api/auth/login',
    json={"email": "test@test.com", "password": "testpassword123"}
)
print(f"Login status: {login_resp.status_code}")
cookies = login_resp.cookies

# Test with numeric values (old format)
response = requests.post(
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
    cookies=cookies
)
print(f"Status (numeric): {response.status_code}")
print(f"Response: {response.text}")

# Test with string values (new format)
response2 = requests.post(
    'http://localhost:8000/api/ml/predict',
    json={
        "Age (yrs)": 25,
        "Blood Group": "A+",
        "Pulse rate(bpm)": 72,
        "Hb(g/dl)": 12.5,
        "Cycle(R/I)": "Regular",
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
    cookies=cookies
)
print(f"Status 2 (string): {response2.status_code}")
print(f"Response 2: {response2.text}")

proc.terminate()