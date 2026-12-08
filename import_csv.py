import os
import pandas as pd
import pymysql

# .env dosyasındaki bilgileri oku
env = {}
with open(".env", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")

# CSV dosyasını oku
df = pd.read_csv("WA_Fn-UseC_-Telco-Customer-Churn.csv")

# Gerekli sütunları seç
columns = [
    "customerID", "gender", "SeniorCitizen",
    "tenure", "MonthlyCharges", "TotalCharges", "Churn"
]

df = df[columns].copy()

# Sayısal alanları düzenle
df["TotalCharges"] = pd.to_numeric(
    df["TotalCharges"], errors="coerce"
)

# NaN değerlerini MySQL NULL olarak aktar
rows = [
    tuple(None if pd.isna(v) else v for v in row)
    for row in df.itertuples(index=False, name=None)
]

# Docker MySQL bağlantısı
connection = pymysql.connect(
    host="127.0.0.1",
    port=3307,
    user="churn_user",
    password=env["MYSQL_PASSWORD"],
    database="deneme_db"
)

try:
    with connection.cursor() as cursor:
        cursor.executemany("""
            INSERT INTO telco_churn
            (customerID, gender, SeniorCitizen, tenure,
             MonthlyCharges, TotalCharges, Churn)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, rows)

    connection.commit()
    print("Aktarılan müşteri sayısı:", len(rows))
finally:
    connection.close()
