# Используем официальный Python образ
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости для PostgreSQL и других библиотек
# dos2unix нужен для конвертации окончаний строк (CRLF -> LF) в Windows-созданных файлах
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    dos2unix \
    && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем весь код приложения
COPY . .

# Конвертируем окончания строк в entrypoint.sh (CRLF -> LF)
# Это важно для Windows-созданных файлов, чтобы избежать "Exec format error"
RUN dos2unix entrypoint.sh || true

# Делаем entrypoint скрипт исполняемым
RUN chmod +x entrypoint.sh

# Создаем директорию для uploads (если нужно)
RUN mkdir -p uploads/images uploads/videos

# Открываем порт
EXPOSE 8000

# Переменная окружения для порта
ENV PORT=8000

# Используем entrypoint скрипт
ENTRYPOINT ["./entrypoint.sh"]

