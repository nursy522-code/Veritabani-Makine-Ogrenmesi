# Veritabanı ve Makine Öğrenmesi Entegrasyonu

## Proje Hakkında

Bu proje, müşteri kaybı (Customer Churn) tahmini yapmak amacıyla geliştirilmiştir. Makine öğrenmesi modelleri kullanılarak müşterilerin hizmeti bırakma olasılığı tahmin edilir. Python, Flask ve MySQL kullanılarak tahmin sonuçları web uygulaması üzerinden sunulur ve veritabanına kaydedilir.

## Kullanılan Teknolojiler

- Python
- Flask
- MySQL
- Pandas ve NumPy
- Scikit-learn
- Logistic Regression
- Random Forest
- Docker ve Docker Compose
- Postman
- Swagger

## Veri Seti

Projede Kaggle üzerinden alınan Telco Customer Churn veri seti kullanılmıştır.

- Toplam kayıt sayısı: 7043
- Hedef değişken: Churn
- Veri ön işleme işlemleri uygulanmıştır.
- Eksik ve sayısal olmayan değerler düzenlenmiştir.

## Makine Öğrenmesi

Projede iki farklı sınıflandırma algoritması kullanılmıştır:

1. Logistic Regression
2. Random Forest

Modellerin performansları karşılaştırılmış ve Logistic Regression modeli web uygulamasında tahmin yapmak için kullanılmıştır.

## Proje Özellikleri

- Müşteri kaybı tahmini
- Flask tabanlı web arayüzü
- MySQL veritabanı entegrasyonu
- Tahmin sonuçlarının veritabanına kaydedilmesi
- REST API üzerinden tahmin işlemi
- Postman ve Swagger ile API testleri
- Docker ile uygulama ve veritabanının birlikte çalıştırılması

## Kurulum ve Çalıştırma

### 1. Projeyi klonlama

```bash
git clone https://github.com/nursy522-code/Veritabani-Makine-Ogrenmesi.git
cd Veritabani-Makine-Ogrenmesi
```

### 2. Ortam değişkenlerini ayarlama

Proje ana dizininde `.env` dosyası oluşturun ve aşağıdaki değişkenleri kendi MySQL bilgilerinizle doldurun:

```env
MYSQL_ROOT_PASSWORD=your_root_password
MYSQL_PASSWORD=your_mysql_password
```

### 3. Docker ile çalıştırma

```bash
docker compose up --build
```

Uygulama başlatıldıktan sonra:

- Web uygulaması: http://localhost:5000

## API Testleri

Tahmin işlemi için `POST /predict` uç noktası kullanılmaktadır.

Örnek JSON:

```json
{
  "gender": 0,
  "SeniorCitizen": 0,
  "tenure": 12,
  "MonthlyCharges": 50,
  "TotalCharges": 600
}
```

## Proje Dosyaları

- `templates.py`: Flask web uygulaması
- `preprocess.py`: Veri ön işleme ve model eğitimi
- `import_csv.py`: CSV verilerinin aktarılması
- `main.py`: Projedeki yardımcı uygulama kodları
- `Dockerfile`: Web uygulamasının Docker imajı
- `docker-compose.yml`: Servislerin yapılandırılması
- `requirements.txt`: Python kütüphaneleri
- `churn_model.pkl`: Eğitilmiş makine öğrenmesi modeli

## Geliştirici
AD: NOUR ALSALAM
SOYAD: ALJUMA
Bilgisayar Mühendisliği – Veritabanı ve Makine Öğrenmesi Entegrasyonu Projesi
