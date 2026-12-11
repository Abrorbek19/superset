import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

# 1. Ma'lumotni o'qish
df = pd.read_csv("data/US_Regional_Sales_Data.csv", encoding="utf-8-sig", thousands=",")
df["OrderDate"] = pd.to_datetime(df["OrderDate"], format="%d/%m/%y")
df["revenue"] = df["Order Quantity"] * df["Unit Price"] * (1 - df["Discount Applied"])

# 2. Oylar bo'yicha jamlash
monthly = df.groupby(df["OrderDate"].dt.to_period("M").dt.to_timestamp())["revenue"].sum().reset_index()
monthly.columns = ["month", "revenue"]

# Birinchi oy (2018-05) to'liq emas: faqat 1 kunlik 8 ta buyurtma. Uni tashlab yuboramiz.
monthly = monthly.iloc[1:].reset_index(drop=True)

# 3. Feature: oy tartib raqami (t)
monthly["t"] = range(len(monthly))

# 4. O'rgatish
model = LinearRegression().fit(monthly[["t"]], monthly["revenue"])
joblib.dump({"model": model, "start": monthly["month"].iloc[0]}, "model.pkl")
print("Model saqlandi, oylar soni:", len(monthly))