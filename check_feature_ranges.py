import pandas as pd

df = pd.read_csv('/home/sangeethsuresh/projects/PCOS_Predictor/data/pcos_train_val_union.csv')
cols = ['Age (yrs)', 'Pulse rate(bpm)', 'Hb(g/dl)', 'Cycle length(days)', 'Waist:Hip Ratio',
        'RBS(mg/dl)', 'Follicle No. (L)', 'Follicle No. (R)', 'II    beta-HCG(mIU/mL)']
print(df[cols].describe().loc[['min', '25%', '50%', '75%', 'max']].T)