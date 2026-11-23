"""Скрипт для создания демо-проектов (авторизация через DATABASE_URL)"""
import os
import sys
import json


def main():
    """Главная функция"""

    # Проверяем, передана ли переменная окружения
    if not os.environ.get('DATABASE_URL'):
        print("[ERROR] Не найдена переменная окружения DATABASE_URL")
        print("\nКак запустить:")
        print("1. railway run python backend/deploy_demo_projects_v2.py")
        print("2. Или через Railway Shell:")
        print("   Положите этот файл в backend/")
        print("   Запустите в Railway Deploy → terminal:")
        print("   $ export DATABASE_URL='<ваш-url-railway-postgresql...>'")
        print("   $ python backend/deploy_demo_projects_v2.py")
        print("\nSQLALCHEMY_DATABASE_URL:")
        with open('config.py', 'r', encoding='utf-8') as f:
            for line in f:
                if 'SQLALCHEMY_DATABASE_URL' in line:
                    print(line.strip())
                    break
        sys.exit(1)

    # Подключение к API Railway через shell wrapper
    # Railway Shell уже имеет доступ к переменным окружения
    sys.path.insert(0, os.path.dirname(__file__))

    from database import SessionLocal, Base, engine
    from models_db import UserDB, ProjectDB
    from datetime import datetime
    import uuid
    import subprocess

    # Создаем user для демо данных
    demo_user_email = "admin@gmail.com"
    db = SessionLocal()

    try:
        # Проверяем пользователя
        admin_user = db.query(UserDB).filter(UserDB.email == demo_user_email).first()

        if not admin_user:
            # Создаем пользователя
            admin_user = UserDB(
                id=str(uuid.uuid4()),
                email=demo_user_email,
                name="Администратор Красного Креста",
                password_hash="admin123",  # Для демо - можно изменить
                is_admin=True,
                is_superuser=True,
                is_deleted=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            print(f"[OK] Создан пользователь: {admin_user.email} (ID: {admin_user.id})")
        else:
            print(f"[OK] Пользователь уже существует: {admin_user.email} (ID: {admin_user.id})")
            admin_user.is_admin = True
            admin_user.is_superuser = True
            admin_user.is_deleted = False
            db.commit()

        # Функция для создания проекта
        def create_project(title, description, max_volunteers, volunteer_type, requirements, category, video_url=None, image_urls=None, deadline_dt=None):
            """Создание проекта"""
            project = ProjectDB(
                id=str(uuid.uuid4()),
                title=title,
                description=description,
                max_volunteers=max_volunteers,
                volunteers_count=0,
                volunteer_type=volunteer_type,
                requirements=requirements,
                category=category,
                video_url=video_url,
                image_urls=image_urls,
                creator_id=admin_user.id,
                creator_name=admin_user.name,
                creator_avatar=admin_user.avatar_url,
                is_published=False,
                moderation_status="pending",
                moderation_notes=None,
                likes_count=0,
                comments_count=0,
                deadline=deadline_dt or datetime.utcnow(),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(project)
            db.commit()
            db.refresh(project)
            return project

        # Демо данные проектов
        projects_data = [
            {
                "title": "Помощь приюту для животных",
                "description": "Сбор корма, подстилок и лекарств для животных в городском приюте. Требуются волонтеры для выгула собак и помощи с уходом за кошками.",
                "max_volunteers": 25,
                "volunteer_type": "general",
                "requirements": "Доброжелательное отношение к животным, готовность работать с разными возрастами и породами.",
                "category": "animals",
                "video_url": "https://www.youtube.com wrapping/dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1548199973-03cce0bbc87b?w=800",
                    "https://images.unsplash.com/photo-1587300003388-59208cc962cb?w=800",
                    "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Донорский пункт «Красный Крест»",
                "description": "Организация работы донорского пункта для сбора крови и компонентов крови. Нужны волонтеры для помощи в регистрации доноров, раздачи информации.",
                "max_volunteers": 15,
                "volunteer_type": "medical",
                "requirements": "Стрессоустойчивость, грамотная речь, готовность к обучению правилам безопасности.",
                "category": "medical",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?w=800",
                    "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800",
                    "https://images.unsplash.com/photo-1581595220890-6c068a1f9773?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Помощь пожилым людям",
                "description": "Помощь пожилым людям в покупке продуктов, уборке квартир, доставке лекарств и сопровождении к врачам.",
                "max_volunteers": 20,
                "volunteer_type": "elderly",
                "requirements": "Внимательность, терпение, умение слушать, наличие транспорта (необязательно).",
                "category": "elderly",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=800",
                    "https://images.unsplash.com/photo-1474552226712-ac0f0961a954?w=800",
                    "https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Экологическая чистота города",
                "description": "Еженедельные субботники по уборке парков, скверов и улиц. Сбор мусора, сортировка, вывоз.",
                "max_volunteers": 30,
                "volunteer_type": "general",
                "requirements": "Наличие удобной одежды и обуви, физическая активность.",
                "category": "environment",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1532996122724-e3c354a0b15b?w=800",
                    "https://images.unsplash.com/photo-1559027615-cd4628902d4a?w=800",
                    "https://images.unsplash.com/photo-1593113598332-cd288d649433?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Питание для нуждающихся",
                "description": "Подготовка и раздача горячих обедов homeless людям. Нужны волонтеры для готовки, доставки, раздачи.",
                "max_volunteers": 18,
                "volunteer_type": "social",
                "requirements": "Кулинарные навыки приветствуются, доброжелательность, пунктуальность.",
                "category": "social",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=800",
                    "https://images.unsplash.com/photo-1482049016688-2d3e1b311543?w=800",
                    "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Помощь в детских домах",
                "description": "Помощь детям в детских домах: проведение досуга, помощь с учебой, подготовка подарков к праздникам.",
                "max_volunteers": 25,
                "volunteer_type": "general",
                "requirements": "Любовь к детям, ответственность, умение работать с детьми.",
                "category": "children",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1587654780291-39c9404d746b?w=800",
                    "https://images.unsplash.com/photo-1609220136736-443140cffec6?w=800",
                    "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Поддержка семей с детьми",
                "description": "Помощь семейам с низким доходом: сбор вещей для новорожденных, организация детских праздников.",
                "max_volunteers": 15,
                "volunteer_type": "general",
                "requirements": "Творческий подход, организаторские навыки, доброжелательность.",
                "category": "children",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1519689680058-324335c77eba?w=800",
                    "https://images.unsplash.com/photo-1509281373149-e957c6296406?w=800",
                    "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            },
            {
                "title": "Помощь беженцам",
                "description": "Помощь беженцам и вынужденным переселенцам: адаптация, поиск работы, помощь с документами.",
                "max_volunteers": 20,
                "volunteer_type": "social",
                "requirements": "Знание языков (русский, английский приветствуется), грамотная речь, стрессоустойчивость.",
                "category": "social",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "image_urls": [
                    "https://images.unsplash.com/photo-1599901860904-17e6ed7083a0?w=800",
                    "https://images.unsplash.com/photo-1555421689-491a97ff2040?w=800",
                    "https://images.unsplash.com/photo-1589394820963-2e72313bdf60?w=800"
                ],
                "deadline": "2026-12-31T23:59:59"
            }
        ]

        print(f"\n{'='*60}")
        print(f"Создание {len(projects_data)} проектов от пользователя: {admin_user.email}")
        print(f"{'='*60}\n")

        created = []
        for i, data in enumerate(projects_data, 1):
            print(f"[{i}/{len(projects_data)}] Создание: {data['title'][:50]}...")
            try:
                project = create_project(
                    title=data["title"],
                    description=data["description"],
                    max_volunteers=data["max_volunteers"],
                    volunteer_type=data["volunteer_type"],
                    requirements=data["requirements"],
                    category=data["category"],
                    video_url=data.get("video_url"),
                    image_urls=data.get("image_urls"),
                    deadline_dt=None  # Используем строковый формат
                )
                created.append(project)
                print(f"  [OK] ID: {project.id}")
                print(f"  [STATUS] Moderation: {project.moderation_status}")
                print(f"  [PUBLISHED] Published: {project.is_published}\n")
            except Exception as e:
                print(f"  [ERROR] Не удалось создать проект: {e}\n")

        print(f"\n{'='*60}")
        print(f"[OK] Успешно создано {len(created)} проектов!")
        print(f"{'='*60}\n")

        print("Все проекты:")
        for i, project in enumerate(created, 1):
            print(f"{i}. {project.title}")
            print(f"   ID: {project.id}")
            print(f"   Статус: {project.moderation_status}")
            print(f"   Опубликовано: {project.is_published}")
            print(f"   Категория: {project.category}")
            print(f"   Макс. волонтеров: {project.max_volunteers}\n")

        print("[NOTE] Примечание:")
        print("   - Все проекты созданы в статусе 'pending' (на модерации)")
        print("   - Все проекты НЕ опубликованы (is_published=False)")
        print("   - Все проекты должны быть одобрены через админ-панель")
        print("   - Можно пройти модерацию через Railway Terminal:")
        print("   $ curl -X PUT 'https:// ваш-proj.railway.app/api/v1/projects/{project_id}/moderate' \\")
        print("     -H 'Content-Type: application/json' \\")
        print("     -d '{\"status\": \"approved\"}' \\")
        print("     -b 'cookie с админ токеном'")
        print()

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()