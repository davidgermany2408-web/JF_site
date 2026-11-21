#!/usr/bin/env python3
"""
Миграция существующих медиафайлов из БД (BYTEA) в файловую систему.

Запуск:
    python migrate_media_to_fs.py

Этот скрипт:
1. Находит все записи в таблице media, у которых есть file_data, но нет file_path
2. Сохраняет файлы на диск в соответствующие поддиректории
3. Обновляет записи в БД, заполняя file_path и очищая file_data (опционально)
"""

import os
import sys
import asyncio
from pathlib import Path

# Добавляем backend в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models_db import MediaDB, Base
from config import DATABASE_URL, UPLOAD_DIR


def migrate_media():
    """Основная функция миграции"""
    print(f"Подключение к БД: {DATABASE_URL}")
    print(f"Директория для файлов: {UPLOAD_DIR}")

    # Создаем engine
    engine = create_engine(DATABASE_URL)

    # Создаем директории если их нет
    type_dirs = {
        "image": "images",
        "video": "videos",
        "audio": "audio",
        "document": "documents",
        "other": "other"
    }

    for subdir in type_dirs.values():
        full_path = os.path.join(UPLOAD_DIR, subdir)
        os.makedirs(full_path, exist_ok=True)
        print(f"Создана директория: {full_path}")

    with Session(engine) as db:
        # Находим все медиа без file_path
        media_to_migrate = db.query(MediaDB).filter(
            (MediaDB.file_path.is_(None) | (MediaDB.file_path == ""))
        ).all()

        print(f"Найдено медиа для миграции: {len(media_to_migrate)}")

        if not media_to_migrate:
            print("Миграция не требуется - все файлы уже имеют file_path")
            return

        migrated = 0
        errors = 0

        for media in media_to_migrate:
            try:
                # Определяем поддиректорию
                subdir = type_dirs.get(media.file_type, "other")

                # Генерируем имя файла (используем оригинальное filename)
                filename = media.filename
                if not filename:
                    filename = f"{media.id}.bin"

                # Путь для сохранения
                file_dir = os.path.join(UPLOAD_DIR, subdir)
                file_path = os.path.join(file_dir, filename)

                # Если файл уже существует, добавляем суффикс
                counter = 1
                original_path = file_path
                while os.path.exists(file_path):
                    name, ext = os.path.splitext(filename)
                    file_path = os.path.join(file_dir, f"{name}_{counter}{ext}")
                    counter += 1

                # Если в старой таблице был file_data, записываем файл
                if hasattr(media, 'file_data') and media.file_data:
                    with open(file_path, 'wb') as f:
                        f.write(media.file_data)
                else:
                    # Создаем пустой файл или файл-заглушку если данных не было
                    with open(file_path, 'wb') as f:
                        f.write(b"")

                # Обновляем запись в БД
                relative_path = os.path.join(subdir, os.path.basename(file_path))
                media.file_path = relative_path
                # Оставляем file_data для обратной совместимости (можно очистить позже)
                # media.file_data = None

                db.commit()

                print(f"  ✓ Мигрирован: {media.id} -> {relative_path} ({media.file_size} bytes)")
                migrated += 1

            except Exception as e:
                print(f"  ✗ Ошибка при миграции {media.id}: {e}")
                db.rollback()
                errors += 1

        print(f"\nМиграция завершена:")
        print(f"  Успешно: {migrated}")
        print(f"  Ошибок: {errors}")


if __name__ == "__main__":
    migrate_media()