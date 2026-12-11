import os
import time

import joblib
import pandas as pd
from sqlalchemy import create_engine

# Postgres'ga ulanish ma'lumotlari (Docker o'zi beradi)
USER = os.getenv("EXAMPLES_USER", "examples")
PASSWORD = os.getenv("EXAMPLES_PASSWORD", "examples")
HOST = os.getenv("EXAMPLES_HOST", "db")
PORT = os.getenv("EXAMPLES_PORT", "5432")
DB = os.getenv("EXAMPLES_DB", "examples")
INTERVAL = int(os.getenv("INTERVAL_SECONDS", "3600"))  # necha soniyada qayta ishlaydi


def make_prediction():
    # 1. O'rgatilgan modelni olish
    model = joblib.load("model.pkl")["model"]

    # 2. Oylik daromadni hisoblash (train.py dagi kabi)
    df = pd.read_csv("data/US_Regional_Sales_Data.csv", encoding="utf-8-sig", thousands=",")
    df["OrderDate"] = pd.to_datetime(df["OrderDate"], format="%d/%m/%y")
    df["revenue"] = df["Order Quantity"] * df["Unit Price"] * (1 - df["Discount Applied"])
    monthly = df.groupby(df["OrderDate"].dt.to_period("M").dt.to_timestamp())["revenue"].sum().reset_index()
    monthly.columns = ["month", "actual_revenue"]

    # Birinchi oy (2018-05) to'liq emas: faqat 1 kunlik 8 ta buyurtma. Uni tashlab yuboramiz.
    monthly = monthly.iloc[1:].reset_index(drop=True)

    # 3. O'tgan oylar uchun model nima deb o'ylagani
    monthly["t"] = range(len(monthly))
    monthly["predicted_revenue"] = model.predict(monthly[["t"]])
    monthly["is_forecast"] = False

    # 4. Kelasi 6 oy uchun bashorat
    n = len(monthly)
    future = pd.DataFrame({
        "month": pd.date_range(monthly["month"].iloc[-1] + pd.offsets.MonthBegin(1), periods=6, freq="MS"),
        "t": range(n, n + 6),
    })
    future["predicted_revenue"] = model.predict(future[["t"]])
    future["actual_revenue"] = None
    future["is_forecast"] = True

    # 5. Ikkalasini birlashtirish
    result = pd.concat([monthly, future])
    result = result[["month", "actual_revenue", "predicted_revenue", "is_forecast"]]
    result["predicted_at"] = pd.Timestamp.now()
    return result

def save_orders(engine):
    df = pd.read_csv("data/US_Regional_Sales_Data.csv", encoding="utf-8-sig", thousands=",")
    df.columns = [c.strip().replace(" ", "_").lstrip("_").lower() for c in df.columns]
    for col in ["procureddate", "orderdate", "shipdate", "deliverydate"]:
        df[col] = pd.to_datetime(df[col], format="%d/%m/%y")
    df["revenue"] = df["order_quantity"] * df["unit_price"] * (1 - df["discount_applied"])
    df["profit"] = df["revenue"] - df["order_quantity"] * df["unit_cost"]
    df.to_sql("sales_orders", engine, if_exists="replace", index=False)

def save_to_postgres(result):
    engine = create_engine(f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")
    result.to_sql("sales_forecast", engine, if_exists="replace", index=False)
    save_orders(engine)

# Avtomatik: har INTERVAL soniyada o'zi qayta ishlaydi
while True:
    try:
        save_to_postgres(make_prediction())
        print("Prediction Postgres'ga yozildi", flush=True)
        time.sleep(INTERVAL)
    except Exception as e:
        print("Xato (10 soniyadan keyin qayta uriniladi):", e, flush=True)
        time.sleep(10)