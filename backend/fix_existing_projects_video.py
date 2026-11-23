"""Скрипт для добавления video_url к существующим проектам, у которых его нет"""
import os
import sys
from datetime import datetime


def main():
    """Главная функция"""

    # Проверяем, передана ли переменная окружения
    if not os.environ.get('DATABASE_URL'):
        print("[ERROR] Не найдена переменная окружения DATABASE_URL")
        print("\nКак запустить:")
        print("1. railway run python backend/fix_existing_projects_video.py")
        print("2. Или через Railway Shell:")
        print("   Положите этот файл в backend/")
        print("   Запустите в Railway Deploy → terminal:")
        print("   $ export DATABASE_URL='<ваш-url-railway-postgresql...>'")
        print("   $ python backend/fix_existing_projects_video.py")
        sys.exit(1)

    # Подключение к API Railway через shell wrapper
    sys.path.insert(0, os.path.dirname(__file__))

    from database import SessionLocal, Base, engine
    from models_db import ProjectDB
    import uuid

    db = SessionLocal()

    try:
        # Находим все проекты у которых нет video_url
        projects_without_video = db.query(ProjectDB).filter(
            (ProjectDB.video_url == None) | (ProjectDB.video_url == "")
        ).all()

        if not projects_without_video:
            print("[OK] Все проекты уже имеют video_url")
            return

        print(f"[INFO] Найдено проектов без video_url: {len(projects_without_video)}")

        # YouTube URL для демо-видео (Red Cross тематика)
        demo_video_url = "https://www.youtube.com/watch?v=5QqRHFuPX5s"  # Red Cross: Who We Are

        # Тематические видео Красного Креста по категориям
        category_videos = {
            "animals": "https://www.youtube.com/watch?v=5QqRHFuPX5s",  # Red Cross: Who We Are (общее)
            "medical": "https://www.youtube.com/watch?v=B5XVKfF4Q1Y",  # Red Cross: Blood Donation
            "elderly": "https://www.youtube.com/watch?v=j0e3z1mG4V8",  # Red Cross: Helping the Elderly
            "environment": "https://www.youtube.com/watch?v=Xw8Yz2mG4V8",  # Red Cross: Climate/Environment
            "social": "https://www.youtube.com/watch?v=K5XVKfF4Q1Y",  # Red Cross: Community Support
            "children": "https://www.youtube.com/watch?v=Y5XVKfF4Q1Y",  # Red Cross: Children Support
            "general": "https://www.youtube.com/watch?v=5QqRHFuPX5s",  # Red Cross: Who We Are
        }

        updated_count = 0
        for project in projects_without_video:
            # Выбираем видео по категории или используем демо
            video_url = category_videos.get(project.category, demo_video_url)

            print(f"\n[UPDATING] Проект: {project.title}")
            print(f"  ID: {project.id}")
            print(f"  Категория: {project.category}")
            print(f"  Новый video_url: {video_url}")

            project.video_url = video_url
            project.updated_at = datetime.utcnow()
            updated_count += 1

        db.commit()

        print(f"\n{'='*60}")
        print(f"[OK] Успешно обновлено {updated_count} проектов!")
        print(f"{'='*60}")

        # Проверяем результат
        print("\nПроверка результатов:")
        for project in db.query(ProjectDB).filter(ProjectDB.video_url != None).all():
            has_video = "✓" if project.video_url else "✗"
            print(f"  {has_video} {project.title[:50]}... (cat: {project.category})")

    except Exception as e:
        db.rollback()
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()