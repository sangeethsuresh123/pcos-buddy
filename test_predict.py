from backend.ml.predictor import get_predictor
p = get_predictor()
result = p.predict({
    'Age (yrs)': 26,
    'Blood Group': 11,
    'Pulse rate(bpm)': 70,
    'Hb(g/dl)': 11.1,
    'Cycle(R/I)': 2,
    'Cycle length(days)': 6,
    'Marraige Status (Yrs)': 3,
    'I   beta-HCG(mIU/mL)': 1.99,
    'II    beta-HCG(mIU/mL)': 181.23,
    'FSH(mIU/mL)': 5.71,
    'Waist:Hip Ratio': 0.88,
    'TSH (mIU/L)': 1.46,
    'PRL(ng/mL)': 21.87,
    'Vit D3 (ng/mL)': 16.9,
    'PRG(ng/mL)': 0.25,
    'RBS(mg/dl)': 110,
    'Weight gain(Y/N)': 0,
    'hair growth(Y/N)': 0,
    'Skin darkening (Y/N)': 0,
    'Hair loss(Y/N)': 1,
    'Reg.Exercise(Y/N)': 1,
    'Follicle No. (L)': 9,
    'Follicle No. (R)': 6
})
print(result)