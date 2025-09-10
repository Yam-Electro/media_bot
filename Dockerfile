FROM python:3.11-slim

# Устанавливаем зависимости
RUN apt-get update && apt-get install -y ffmpeg curl cron && rm -rf /var/lib/apt/lists/*

# Рабочая директория
WORKDIR /app

# Копируем зависимости Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем файлы проекта
COPY . .

# RUN mkdir -p /app/downloads

# Добавляем задачу cron
RUN chmod +x /app/duckdns.sh && \
    echo "*/5 * * * * root /app/duckdns.sh" > /etc/cron.d/duckdns && \
    chmod 0644 /etc/cron.d/duckdns && \
    crontab /etc/cron.d/duckdns

# Запуск cron и бота
CMD cron && python bot.py

