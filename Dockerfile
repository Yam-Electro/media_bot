FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/downloads

# Запускаем бота и HTTP сервер
CMD ["sh", "-c", "python3 -m http.server 8000 --directory /app/downloads & python3 bot.py"]
