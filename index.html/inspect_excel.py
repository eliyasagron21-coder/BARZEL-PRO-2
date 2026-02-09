
import pandas as pd
import openpyxl

try:
    df = pd.read_excel('טבלת סיכום פורמט.xlsx', header=None, engine='openpyxl')
    print("Shape:", df.shape)
    print("Non-null values:")
    for r in range(min(20, df.shape[0])):
        for c in range(min(15, df.shape[1])):
            val = df.iloc[r, c]
            if pd.notna(val):
                print(f"Cell({r}, {c}): {val}")
except Exception as e:
    print(e)
