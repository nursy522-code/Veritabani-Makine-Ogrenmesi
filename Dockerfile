
# Python imajı
FROM python:3.12-slim

# Çalışma dizini
WORKDIR /app

# Bağımlılık dosyasını kopyala
COPY requirements.txt .

# Python kütüphanelerini yükle
RUN pip install --no-cache-dir -r requirements.txt

# Proje dosyalarını kopyala
COPY . .

# Flask portu
EXPOSE 5000

# Flask uygulamasını başlat
CMD ["python", "templates.py"]
