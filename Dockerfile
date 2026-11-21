# Используем официальный Python образ
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости для PostgreSQL и других библиотек
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей из backend
COPY backend/requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем весь код приложения из backend
COPY backend/ .

# Делаем entrypoint скрипт исполняемым
RUN chmod +x entrypoint.sh

# Создаем директорию для uploads (если нужно) - все поддиректории для разных типов файлов
RUN mkdir -p uploads/images uploads/videos uploads/documents uploads/audio uploads/other

# Открываем порт
EXPOSE 8000

# Переменная окружения для порта
ENV PORT=8000

# Используем entrypoint скрипт
ENTRYPOINT ["./entrypoint.sh"]