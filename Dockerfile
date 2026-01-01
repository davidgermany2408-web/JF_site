# Dockerfile для FastAPI backend
FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Создание рабочей директории
WORKDIR /app

# Копирование зависимостей
COPY backend/requirements.txt .

# Установка Python зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода приложения
COPY backend/ .

# Создание директории для загрузок
RUN mkdir -p uploads/images uploads/videos

# Копирование и настройка скрипта запуска
COPY backend/start.sh .
RUN chmod +x start.sh

# Создание директории для шаблонов (для админ-панели)
RUN mkdir -p templates

# Открытие порта
EXPOSE 8000

# Команда запуска
CMD ["./start.sh"]

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Создание рабочей директории
WORKDIR /app

# Копирование зависимостей
COPY backend/requirements.txt .

# Установка Python зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода приложения
COPY backend/ .

# Создание директории для загрузок
RUN mkdir -p uploads/images uploads/videos

# Копирование и настройка скрипта запуска
COPY backend/start.sh .
RUN chmod +x start.sh

# Создание директории для шаблонов (для админ-панели)
RUN mkdir -p templates

# Открытие порта
EXPOSE 8000

# Команда запуска
CMD ["./start.sh"]