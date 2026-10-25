import json
import requests
import time

# Start backend with PYTHONPATH
import subprocess
import os

env = os.environ.copy()
env['PYTHONPATH'] = '/home/sangeethsuresh/projects/PCOS_Predictor'

proc = subprocess.Popen(
    ['/home/sangeethsuresh/projects/chatbot/venv/bin/python', '-m', 'backend.app'],
    cwd='/home/sangeethsuresh/projects/chatbot',
    env=env,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

# Wait for server to start
time.sleep(5)

# Test prediction
try:
    resp = requests.post(
        'http://localhost:8000/api/ml/predict',
        json={"Age (yrs)": 28, "Blood Group": 11, "Pulse rate(bpm)": 72, "Hb(g/dl)": 12.5,
              "Cycle(R/I)": 4, "Cycle length(days)": 35, "Marraige Status (Yrs)": 3,
              "I   beta-HCG(mIU/mL)": 1.99, "II    beta-HCG(mIU/mL)": 181.23,
              "FSH(mIU/mL)": 5.71, "Waist:Hip Ratio": 0.88, "TSH (mIU/L)": 2.0,
              "PRL(ng/mL)": 21.87, "Vit D3 (ng/mL)": 16.9, "PRG(ng/mL)": 0.25,
              "RBS(mg/dl)": 110, "Weight gain(Y/N)": 1, "hair growth(Y/N)": 0,
              "Skin darkening (Y/N)": 1, "Hair loss(Y/N)": 1, "Reg.Exercise(Y/N)": 0,
              "Follicle No. (L)": 11, "Follicle No. (R)": 9},
        timeout=10
    )
    print(resp.status_code)
    print(resp.json())
except Exception as e:
    print(f"Error: {e}")

proc.terminate()