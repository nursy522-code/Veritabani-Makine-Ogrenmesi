
import os
from flask import Flask, render_template, request
from flasgger import Swagger
import pymysql
import joblib
import pandas as pd

app = Flask(__name__, template_folder='.')

# Swagger API dokümantasyonu
swagger = Swagger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "Churn Prediction API",
        "description": "Müşteri kaybı tahmin servisi",
        "version": "1.0.0"
    }
})

# Eğitilmiş modeli yüklüyoruz
model = joblib.load('churn_model.pkl')


def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "deneme_db"),
        cursorclass=pymysql.cursors.DictCursor
    )



# JSON API ENDPOINT'LERİ


# API sağlık kontrolü
@app.route('/api/health', methods=['GET'])
def api_health():
    """
    API sağlık kontrolü
    ---
    tags:
      - API
    responses:
      200:
        description: API başarıyla çalışıyor
        schema:
          type: object
          properties:
            status:
              type: string
              example: success
            message:
              type: string
              example: Churn Prediction API çalışıyor.
    """
    return {
        "status": "success",
        "message": "Churn Prediction API çalışıyor."
    }, 200


# Müşteri kaybı tahmini
@app.route('/api/predict', methods=['POST'])
def api_predict():
    """
    Müşteri kaybı tahmini oluştur
    ---
    tags:
      - Prediction
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - gender
            - SeniorCitizen
            - tenure
            - MonthlyCharges
            - TotalCharges
          properties:
            gender:
              type: integer
              enum: [0, 1]
              example: 0
            SeniorCitizen:
              type: integer
              enum: [0, 1]
              example: 0
            tenure:
              type: integer
              example: 12
            MonthlyCharges:
              type: number
              example: 50
            TotalCharges:
              type: number
              example: 600
    responses:
      200:
        description: Tahmin başarıyla oluşturuldu
      400:
        description: Eksik veya hatalı veri gönderildi
      500:
        description: Sunucu hatası
    """
    connection = None

    try:
        data = request.get_json()

        if not data:
            return {
                "status": "error",
                "message": "JSON verisi gönderilmedi."
            }, 400

        required_fields = [
            "gender",
            "SeniorCitizen",
            "tenure",
            "MonthlyCharges",
            "TotalCharges"
        ]

        for field in required_fields:
            if field not in data:
                return {
                    "status": "error",
                    "message": f"Eksik alan: {field}"
                }, 400

        gender = int(data["gender"])
        senior_citizen = int(data["SeniorCitizen"])
        tenure = int(data["tenure"])
        monthly_charges = float(data["MonthlyCharges"])
        total_charges = float(data["TotalCharges"])

        if gender not in [0, 1] or senior_citizen not in [0, 1]:
            return {
                "status": "error",
                "message": "gender ve SeniorCitizen 0 veya 1 olmalıdır."
            }, 400

        if not 0 <= tenure <= 72:
            return {
                "status": "error",
                "message": "tenure 0 ile 72 arasında olmalıdır."
            }, 400

        if not 0 <= monthly_charges <= 150:
            return {
                "status": "error",
                "message": "MonthlyCharges 0 ile 150 arasında olmalıdır."
            }, 400

        if not 0 <= total_charges <= 10000:
            return {
                "status": "error",
                "message": "TotalCharges 0 ile 10000 arasında olmalıdır."
            }, 400

        input_data = pd.DataFrame(
            [[gender, senior_citizen, tenure,
              monthly_charges, total_charges]],
            columns=[
                "gender", "SeniorCitizen", "tenure",
                "MonthlyCharges", "TotalCharges"
            ]
        )

        prediction = int(model.predict(input_data)[0])
        probability = float(model.predict_proba(input_data)[0][1])
        probability_percent = round(probability * 100, 2)

        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO web_predictions
                (gender, SeniorCitizen, tenure,
                 MonthlyCharges, TotalCharges,
                 prediction, probability)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                gender,
                senior_citizen,
                tenure,
                monthly_charges,
                total_charges,
                prediction,
                probability_percent
            ))

        connection.commit()

        return {
            "status": "success",
            "prediction": prediction,
            "result": "Churn" if prediction == 1 else "Sadık müşteri",
            "churn_probability": probability_percent,
            "message": "Tahmin başarıyla oluşturuldu ve veritabanına kaydedildi."
        }, 200

    except (ValueError, TypeError):
        return {
            "status": "error",
            "message": "Gönderilen alanların veri türlerini kontrol edin."
        }, 400

    except Exception:
        if connection:
            connection.rollback()

        return {
            "status": "error",
            "message": "Tahmin sırasında sunucu hatası oluştu."
        }, 500

    finally:
        if connection:
            connection.close()



# WEB UYGULAMASI


# Ana sayfa
@app.route('/')
def index():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # Mevcut müşteri listesi
            cursor.execute("""
                SELECT id, customerID, gender, SeniorCitizen,
                       tenure, MonthlyCharges, TotalCharges,
                       Churn, prediction
                FROM telco_churn
                LIMIT 25
            """)
            results = cursor.fetchall()

            # Web üzerinden yapılan son 20 tahmin
            cursor.execute("""
                SELECT *
                FROM web_predictions
                ORDER BY id DESC
                LIMIT 20
            """)
            predictions = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        'index.html',
        data=results,
        predictions=predictions
    )


# Yeni müşteri tahmini
@app.route('/predict', methods=['POST'])
def predict():
    connection = None

    try:
        gender = int(request.form['gender'])
        senior_citizen = int(request.form['SeniorCitizen'])
        tenure = int(request.form['tenure'])
        monthly_charges = float(request.form['MonthlyCharges'])
        total_charges = float(request.form['TotalCharges'])

        input_data = pd.DataFrame(
            [[gender, senior_citizen, tenure,
              monthly_charges, total_charges]],
            columns=[
                'gender', 'SeniorCitizen', 'tenure',
                'MonthlyCharges', 'TotalCharges'
            ]
        )

        # Model tahmini
        prediction = int(model.predict(input_data)[0])
        probability = float(model.predict_proba(input_data)[0][1])

        # Tahmini MySQL'e kaydet
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO web_predictions
                (gender, SeniorCitizen, tenure,
                 MonthlyCharges, TotalCharges,
                 prediction, probability)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                gender,
                senior_citizen,
                tenure,
                monthly_charges,
                total_charges,
                prediction,
                round(probability * 100, 2)
            ))

        connection.commit()

        return render_template(
            'result.html',
            prediction=prediction,
            probability=round(probability * 100, 2)
        )

    except Exception as e:
        if connection:
            connection.rollback()

        return f"Tahmin sırasında bir hata oluştu: {e}"

    finally:
        if connection:
            connection.close()



# UYGULAMAYI BAŞLAT


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
