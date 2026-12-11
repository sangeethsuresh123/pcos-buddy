import pandas as pd

df = pd.read_csv('/home/sangeethsuresh/projects/PCOS_Predictor/data/pcos_train_val_union.csv')
print("PCOS rate by Cycle(R/I) value:")
print(df.groupby('Cycle(R/I)')['PCOS (Y/N)'].agg(['count', 'mean']).rename(columns={'mean': 'pcos_rate'}))
print()
print("PCOS rate by key binary features:")
for col in ['Weight gain(Y/N)', 'hair growth(Y/N)', 'Hair loss(Y/N)', 'Reg.Exercise(Y/N)']:
    print(df.groupby(col)['PCOS (Y/N)'].agg(['count', 'mean']).rename(columns={'mean': 'pcos_rate'}))
print()
print("Mean follicle counts by PCOS:")
print(df.groupby('PCOS (Y/N)')[['Follicle No. (L)', 'Follicle No. (R)']].mean())