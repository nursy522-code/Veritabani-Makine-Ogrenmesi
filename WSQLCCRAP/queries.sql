USE deneme_db;

-- Veritabanındaki tabloları listeleme
SHOW TABLES;

-- Telco churn tablosundaki kayıt sayısı
SELECT COUNT(*) FROM telco_churn;

-- Telco churn tablosunun sütunlarını inceleme
DESCRIBE telco_churn;

-- Müşteri ve tahmin bilgilerini görüntüleme
SELECT id, customerID, Churn, prediction
FROM telco_churn
LIMIT 10;

-- Web üzerinden yapılan tahminleri görüntüleme
SELECT *
FROM web_predictions
ORDER BY timestamp DESC
LIMIT 10;

-- Makine öğrenmesi verilerini görüntüleme
SELECT *
FROM ml_data
LIMIT 10;

-- MySQL sunucu bilgileri
SELECT @@hostname, @@port, VERSION();

-- Bağlantı kullanıcı bilgileri
SELECT USER(), CURRENT_USER();