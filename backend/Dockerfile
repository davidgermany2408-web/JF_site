# Используем официальный Python образ
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости для PostgreSQL и других библиотек
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем entrypoint скрипт отдельно (для кэширования)
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Копируем весь код приложения
COPY . .

# Создаем директорию для uploads (если нужно)
RUN mkdir -p uploads/images uploads/videos

# Открываем порт
EXPOSE 8000

# Переменная окружения для порта
ENV PORT=8000

# Используем entrypoint скрипт
ENTRYPOINT ["/app/entrypoint.sh"]

