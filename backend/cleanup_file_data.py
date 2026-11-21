#!/usr/bin/env python3
"""Очистка устаревшего столбца file_data после миграции медиафайлов"""

import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models_db import MediaDB
from config import DATABASE_URL


def cleanup_file_data():
    """Очищает столбец file_data у всех записей, где уже есть file_path"""
    print("Подключение к БД для очистки file_data...")
    print(f"DATABASE_URL: {DATABASE_URL}")

    try:
        engine = create_engine(DATABASE_URL)
        with Session(engine) as db:
            # Обновляем записи, где есть file_path и file_data
            count = db.query(MediaDB).filter(
                MediaDB.file_path.isnot(None),
                MediaDB.file_data.isnot(None)
            ).count()

            if count > 0:
                db.query(MediaDB).filter(
                    MediaDB.file_path.isnot(None),
                    MediaDB.file_data.isnot(None)
                ).update({"file_data": None}, synchronize_session=False)
                db.commit()
                print(f"Очистили file_data у {count} записей")
            else:
                print("Нет записей для очистки")
    except Exception as e:
        print(f"Ошибка при очистке: {e}")
        sys.exit(1)


if __name__ == "__main__":
    cleanup_file_data()
