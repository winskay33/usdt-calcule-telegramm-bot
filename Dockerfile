FROM python:3.11-slim

WORKDIR /app

# Устанавливаем зависимости для matplotlib
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libfreetype6-dev \
    libpng-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Создаем папку для временных файлов
RUN mkdir -p /tmp

CMD ["python", "bot.py"]