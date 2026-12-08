from flask import Flask
import pymysql
import pandas as pd
import os

app = Flask(__name__)

csv_path = "WA_Fn-UseC_-Telco-Customer-Churn.csv"


def get_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='GuvenliSifre123!',
        database='deneme_db',
        cursorclass=pymysql.cursors.DictCursor
    )


def init_db():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS telco_churn (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    customerID VARCHAR(50),
                    gender VARCHAR(20),
                    SeniorCitizen INT,
                    tenure INT,
                    MonthlyCharges FLOAT,
                    TotalCharges VARCHAR(50),
                    Churn VARCHAR(10)
                )
            """)

            connection.commit()

    finally:
        connection.close()


init_db()


@app.route('/')
def load_kaggle_data():
    try:

        if not os.path.exists(csv_path):
            return f"CSV dosyası proje klasöründe bulunamadı: {csv_path}"

        # CSV dosyasını oku
        df = pd.read_csv(csv_path)

        connection = get_connection()

        with connection.cursor() as cursor:

            # Daha önce veri yüklenmiş mi?
            cursor.execute("SELECT COUNT(*) AS count FROM telco_churn")
            result = cursor.fetchone()

            # Tablo boşsa CSV verilerini aktar
            if result['count'] == 0:

                for _, row in df.iterrows():

                    cursor.execute("""
                        INSERT INTO telco_churn
                        (customerID, gender, SeniorCitizen, tenure,
                         MonthlyCharges, TotalCharges, Churn)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        str(row['customerID']),
                        str(row['gender']),
                        int(row['SeniorCitizen']),
                        int(row['tenure']),
                        float(row['MonthlyCharges']),
                        str(row['TotalCharges']),
                        str(row['Churn'])
                    ))

                connection.commit()

        connection.close()

        return f"""
        <h2>Gerçek Kaggle Veri Seti Başarıyla Yüklendi! 🎉</h2>

        <p><b>Dosya:</b> {csv_path}</p>

        <p><b>CSV'den okunan toplam satır:</b> {len(df)}</p>

        <p><b>MySQL tablosu:</b> telco_churn</p>

        <p>
        Gerçek veri seti MySQL veritabanına başarıyla aktarıldı.
        </p>

        <p>
        <b>Gerçek veri seti aşaması tamamlandı! ✔️</b>
        </p>
        """

    except Exception as e:
        return f"Bir hata oluştu: {e}"


if __name__ == '__main__':
    app.run(debug=True)