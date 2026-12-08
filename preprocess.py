import os
import pymysql
import pandas as pd

# .env dosyasındaki bilgileri oku
env = {}

with open(".env", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")

os.environ["DB_PASSWORD"] = env["MYSQL_PASSWORD"]


def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3307")),
        user=os.getenv("DB_USER", "churn_user"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "deneme_db"),
        cursorclass=pymysql.cursors.DictCursor
    )



# 1. MYSQL'DEN VERİYİ AL


connection = get_connection()

with connection.cursor() as cursor:
    cursor.execute("SELECT * FROM telco_churn")
    rows = cursor.fetchall()

connection.close()

df = pd.DataFrame(rows)

print("TEMİZLEME ÖNCESİ")
print(df.dtypes)



# 2. ID'Yİ SAKLA


db_ids = df['id'].copy()



# 3. VERİ TEMİZLEME


# Model için kullanılmayacak sütunları kaldır
df = df.drop(columns=['customerID', 'id', 'prediction'])

# TotalCharges'ı sayısal tipe çevir
df['TotalCharges'] = pd.to_numeric(
    df['TotalCharges'],
    errors='coerce'
)

# Eksik TotalCharges değerlerini 0 yap
df['TotalCharges'] = df['TotalCharges'].fillna(0)

# Churn değerlerini 0 ve 1'e dönüştür
df['Churn'] = df['Churn'].map({
    'No': 0,
    'Yes': 1
})

# Gender değerlerini 0 ve 1'e dönüştür
df['gender'] = df['gender'].map({
    'Female': 0,
    'Male': 1
})


print("\nTEMİZLEME SONRASI")
print(df.dtypes)

print("\nEKSİK DEĞERLER")
print(df.isnull().sum())

print("\nİLK 5 TEMİZLENMİŞ KAYIT")
print(df.head())



# 4. X VE y OLUŞTUR


X = df.drop(columns=['Churn'])
y = df['Churn']

print("\nX VE y")
print("X boyutu:", X.shape)
print("y boyutu:", y.shape)

print("\nX İLK 5 KAYIT")
print(X.head())

print("\ny İLK 5 KAYIT")
print(y.head())



# 5. TRAIN / TEST AYIR


from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTRAIN / TEST")
print("X_train:", X_train.shape)
print("X_test :", X_test.shape)
print("y_train:", y_train.shape)
print("y_test :", y_test.shape)

# 6. LOGISTIC REGRESSION

from sklearn.linear_model import LogisticRegression

model = LogisticRegression(max_iter=1000)

model.fit(X_train, y_train)

print("\nMODEL EĞİTİMİ")
print("Logistic Regression modeli başarıyla eğitildi.")

# 7. TAHMİN

y_pred = model.predict(X_test)

print("\nTAHMİNLER")
print("İlk 10 gerçek değer:")
print(y_test.head(10).values)

print("İlk 10 tahmin:")
print(y_pred[:10])

# 8. MODEL PERFORMANSI

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print("\nMODEL PERFORMANSI")
print("Accuracy :", accuracy)
print("Precision:", precision)
print("Recall   :", recall)
print("F1 Score :", f1)

# 9. TÜM MÜŞTERİLERİN TAHMİNLERİNİ MYSQL'E YAZ

all_predictions = model.predict(X)

connection = get_connection()

with connection.cursor() as cursor:
    for customer_db_id, prediction in zip(db_ids, all_predictions):
        cursor.execute(
            """
            UPDATE telco_churn
            SET prediction = %s
            WHERE id = %s
            """,
            (int(prediction), int(customer_db_id))
        )

connection.commit()
connection.close()

print("\nMYSQL'E TAHMİNLER YAZILDI")
print("Toplam tahmin edilen müşteri:", len(all_predictions))

# 10. RANDOM FOREST MODELİ

from sklearn.ensemble import RandomForestClassifier

rf_model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

rf_model.fit(X_train, y_train)

print("\nRANDOM FOREST EĞİTİMİ")
print("Random Forest modeli başarıyla eğitildi.")

# Test verileri üzerinde tahmin
rf_pred = rf_model.predict(X_test)

print("\nRANDOM FOREST TAHMİNLERİ")
print("İlk 10 tahmin:")
print(rf_pred[:10])

# 11. RANDOM FOREST PERFORMANSI

rf_accuracy = accuracy_score(y_test, rf_pred)
rf_precision = precision_score(y_test, rf_pred)
rf_recall = recall_score(y_test, rf_pred)
rf_f1 = f1_score(y_test, rf_pred)

print("\nRANDOM FOREST PERFORMANSI")
print("Accuracy :", rf_accuracy)
print("Precision:", rf_precision)
print("Recall   :", rf_recall)
print("F1 Score :", rf_f1)

import joblib

# Eğitilen final Logistic Regression modelini kaydediyoruz
joblib.dump(model, 'churn_model.pkl')
print("\nMODEL KAYDEDİLDİ ")
print("churn_model.pkl dosyası başarıyla oluşturuldu.")

# 12. MODEL PERFORMANS GRAFİKLERİ

import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay

models = ['Logistic Regression', 'Random Forest']

accuracy_values = [accuracy, rf_accuracy]
precision_values = [precision, rf_precision]
recall_values = [recall, rf_recall]
f1_values = [f1, rf_f1]


# 1. ACCURACY KARŞILAŞTIRMASI
plt.figure(figsize=(8, 5))

bars = plt.bar(models, accuracy_values)

plt.title('Model Accuracy Karşılaştırması')
plt.ylabel('Accuracy')
plt.ylim(0, 1)

for bar, value in zip(bars, accuracy_values):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.02,
        f'{value:.2%}',
        ha='center',
        fontsize=11
    )

plt.tight_layout()
plt.savefig('accuracy_comparison.png', dpi=300)
plt.show()


# 2. PRECISION, RECALL VE F1 KARŞILAŞTIRMASI
metrics = ['Precision', 'Recall', 'F1 Score']

logistic_values = [precision, recall, f1]
random_forest_values = [rf_precision, rf_recall, rf_f1]

x = range(len(metrics))
width = 0.35

plt.figure(figsize=(9, 5))

bars1 = plt.bar(
    [i - width / 2 for i in x],
    logistic_values,
    width,
    label='Logistic Regression'
)

bars2 = plt.bar(
    [i + width / 2 for i in x],
    random_forest_values,
    width,
    label='Random Forest'
)

for bars in [bars1, bars2]:
    for bar in bars:
        value = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.015,
            f'{value:.2%}',
            ha='center',
            fontsize=9
        )

plt.xticks(list(x), metrics)
plt.ylabel('Score')
plt.ylim(0, 1)
plt.title('Model Performans Karşılaştırması')
plt.legend()

plt.tight_layout()
plt.savefig('model_metrics.png', dpi=300)
plt.show()


# 3. LOGISTIC REGRESSION CONFUSION MATRIX
fig, ax = plt.subplots(figsize=(7, 5))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_pred,
    display_labels=['Sadık', 'Churn'],
    values_format='d',
    cmap='Blues',
    ax=ax
)

plt.title('Logistic Regression Confusion Matrix')
plt.tight_layout()
plt.savefig('logistic_confusion_matrix.png', dpi=300)
plt.show()


# 4. RANDOM FOREST CONFUSION MATRIX
fig, ax = plt.subplots(figsize=(7, 5))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    rf_pred,
    display_labels=['Sadık', 'Churn'],
    values_format='d',
    cmap='Greens',
    ax=ax
)

plt.title('Random Forest Confusion Matrix')
plt.tight_layout()
plt.savefig('random_forest_confusion_matrix.png', dpi=300)
plt.show()


print("\nGRAFİKLER OLUŞTURULDU")
print("4 performans grafiği başarıyla kaydedildi.")
print("Grafiklerde yüzdelik değerler gösteriliyor.")
