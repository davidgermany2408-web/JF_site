"""Скрипт для создания демо-проектов от пользователя admin@gmail.com"""
import sys
import os

# Добавляем backend в path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database import SessionLocal, Base, engine
from models_db import UserDB, ProjectDB
from datetime import datetime
import uuid
from dateutil import parser as date_parser

# Демо данные для проектов Красного Креста
DEMO_PROJECTS = [
    {
        "title": "Помощь приюту для животных",
        "description": "Сбор корма, подстилок и лекарств для животных в городском приюте. Требуются волонтеры для выгула собак и помощи с уходом за кошками.",
        "max_volunteers": 25,
        "volunteer_type": "general",
        "requirements": "Доброжелательное отношение к животным, готовность работать с разными возрастами и породами.",
        "category": "animals",
        "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "image_urls": [
            "https://images.unsplash.com/photo-1548199973-03cce0bbc87b?w=800",
            "https://images.unsplash.com/photo-1587300003388-59208cc962cb?w=800",
            "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=800"
        ],
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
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
        "deadline": datetime(2026, 12, 31, 23, 59, 59)
    }
]


def get_or_create_admin_user(db: SessionLocal):
    """Получить или создать пользователя admin@gmail.com"""
    # Пытаемся найти пользователя по email
    admin_user = db.query(UserDB).filter(UserDB.email == "admin@gmail.com").first()

    if not admin_user:
        # Создаем пользователя admin@gmail.com
        admin_user = UserDB(
            id=str(uuid.uuid4()),
            email="admin@gmail.com",
            name="Администратор Красного Креста",
            password_hash="admin123",  # Для демо - можно изменить
            is_admin=True,
            is_superuser=True,
            is_deleted=False
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        print(f"[OK] Создан пользователь: {admin_user.email} (ID: {admin_user.id})")
    else:
        print(f"[OK] Пользователь уже существует: {admin_user.email} (ID: {admin_user.id})")

    return admin_user


def create_demo_projects(db: SessionLocal, user: UserDB):
    """Создание демо-проектов от имени пользователя"""
    print(f"\n{'='*60}")
    print(f"Создание {len(DEMO_PROJECTS)} проектов от пользователя: {user.email}")
    print(f"{'='*60}\n")

    created_projects = []

    for i, project_data in enumerate(DEMO_PROJECTS, 1):
        print(f"[{i}/{len(DEMO_PROJECTS)}] Создание проекта: {project_data['title']}")

        # Создаем проект
        project = ProjectDB(
            id=str(uuid.uuid4()),
            title=project_data["title"],
            description=project_data["description"],
            max_volunteers=project_data["max_volunteers"],
            volunteers_count=0,
            volunteer_type=project_data["volunteer_type"],
            requirements=project_data["requirements"],
            category=project_data["category"],
            video_url=project_data.get("video_url"),
            image_urls=project_data.get("image_urls"),
            creator_id=user.id,
            creator_name=user.name,
            creator_avatar=user.avatar_url,
            is_published=False,  # Все проекты на модерации
            moderation_status="pending",  # Все проекты в статусе pending
            likes_count=0,
            comments_count=0,
            deadline=project_data.get("deadline")
        )

        db.add(project)
        db.commit()
        db.refresh(project)
        created_projects.append(project)

        print(f"  [OK] ID: {project.id}")
        print(f"  [STATUS] Статус: {project.moderation_status}")
        print(f"  [PUBLISHED] Опубликовано: {project.is_published}")
        print(f"  [MAX] Макс. волонтеров: {project.max_volunteers}")
        print()

    return created_projects


def main():
    """Главная функция"""
    print("\n" + "="*60)
    print("Создание демо-проектов для Красного Креста")
    print("="*60 + "\n")

    # Создаем сессию БД
    db = SessionLocal()

    try:
        # Получаем или создаем пользователя admin@gmail.com
        admin_user = get_or_create_admin_user(db)

        # Создаем демо-проекты
        projects = create_demo_projects(db, admin_user)

        print(f"\n{'='*60}")
        print(f"[OK] Успешно создано {len(projects)} проектов!")
        print(f"{'='*60}\n")
        print("Все проекты:")
        for i, project in enumerate(projects, 1):
            print(f"{i}. {project.title}")
            print(f"   ID: {project.id}")
            print(f"   Статус: {project.moderation_status}")
            print(f"   Опубликовано: {project.is_published}")
            print(f"   Категория: {project.category}")
            print(f"   Макс. волонтеров: {project.max_volunteers}")
            print()

        print("[NOTE] Примечание:")
        print("   - Все проекты созданы в статусе 'pending' (на модерации)")
        print("   - Все проекты НЕ опубликованы (is_published=False)")
        print("   - Все проекты должны быть одобрены через админ-панель")
        print("   - Видео и фото загружены через Unsplash (демо-ссылки)")
        print("   - Для изменения статуса используйте админ-панель")
        print()

    except Exception as e:
        print(f"\n[ERROR] Ошибка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
