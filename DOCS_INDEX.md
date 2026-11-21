# 📚 Индекс документации JamikiFund

## Основные документы

### 🚀 [README.md](README.md)
**Главный файл проекта** - содержит:
- Описание проекта
- Технологический стек
- Структура проекта
- Быстрый старт для разработки
- Ссылки на другую документацию

**Начните отсюда, если вы новый разработчик!**

---

### 🚀 [DEPLOYMENT.md](DEPLOYMENT.md)
**Полное руководство по деплою в production** - содержит:
- Быстрый старт для production
- Подготовка к production
- Пошаговая инструкция по деплою на Railway
- Настройка Flutter приложения для production
- Проверка безопасности
- Тестирование
- Решение проблем
- Мониторинг и поддержка

**Используйте этот файл для деплоя в production!**

---

### ✅ [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md)
**Чеклист для production** - содержит:
- Обязательные настройки
- Рекомендуемые настройки
- Проверка безопасности
- Тестирование
- Мониторинг
- Финальная проверка

**Используйте этот файл как чеклист перед запуском!**

---

### 📋 [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md)
**Техническая спецификация проекта** - содержит:
- Архитектура базы данных
- API endpoints (полный список)
- Функциональные требования
- Особенности реализации
- Переменные окружения
- Структура проекта

**Используйте этот файл для понимания архитектуры!**

---

### 🌐 [docs/jamikifund-deployment-diagram.svg](docs/jamikifund-deployment-diagram.svg)
**Диаграмма развёртывания (SVG)** — русский текст читается нормально · откройте в браузере

### 🌐 [docs/jamikifund-deployment-diagram.html](docs/jamikifund-deployment-diagram.html)
Просмотр SVG + кнопка **Скачать PNG**

### 🖼 [docs/jamikifund-deployment-diagram.png](docs/jamikifund-deployment-diagram.png)
PNG (если из PlantUML — может быть с ошибками шрифта; лучше SVG)

### 📄 [docs/jamikifund-deployment-diagram.puml](docs/jamikifund-deployment-diagram.puml)
**PlantUML — диаграмма развёртывания** → [plantuml.com](https://www.plantuml.com/plantuml/uml/) → Export PNG/SVG

### 📄 [docs/jamikifund-feed-algorithm.puml](docs/jamikifund-feed-algorithm.puml)
**PlantUML — алгоритм ленты проектов** (блок-схема FeedScreen)

---

### 📊 [docs/jamikifund-donation-algorithm.svg](docs/jamikifund-donation-algorithm.svg)
**Алгоритм оформления поддержки проекта** — блок-схема (сетка, как на учебном примере) · [HTML](docs/jamikifund-donation-algorithm.html)

### 📊 [docs/jamikifund-feed-algorithm.html](docs/jamikifund-feed-algorithm.html)
**Алгоритм формирования и отображения ленты проектов** — блок-схема (GOST-стиль):
- FeedScreen, загрузка API, фильтрация, PageView, видео
- **Скачать PNG**

---

### 🧩 [docs/jamikifund-component-diagram.html](docs/jamikifund-component-diagram.html)
**Рисунок 3.1 — Диаграмма компонентов (UML)** — содержит:
- Пакеты View / Controller, PostgreSQL, Redis
- Стиль как в учебной UML-диаграмме (розовые компоненты, серый фон)
- **Скачать PNG** одной кнопкой

---

### 📱 [docs/jamikifund-mobile-architecture.html](docs/jamikifund-mobile-architecture.html)
**Схема мобильного приложения (HTML, белый фон)** — содержит:
- Диаграммы Mermaid: архитектура, слои, навигация, авторизация
- Выбор схемы в списке и **скачивание в PNG**
- Кнопка «Скачать PDF (все)» для всего документа
- Откройте файл в браузере (нужен интернет для Mermaid и html2canvas CDN)

---

### 🔄 [REGENERATION_PROMPT.md](REGENERATION_PROMPT.md)
**Промпт для регенерации проекта** - содержит:
- Полное описание проекта
- Технический стек
- Структура базы данных
- API endpoints
- Функциональность
- Требования к коду

**Используйте этот файл для регенерации проекта с нуля!**

---

## Примеры конфигурации

### Backend
- **`backend/env.production.example`** - Пример переменных окружения для production backend

### Flutter
- **`jamiki_fund/env.production.example`** - Пример переменных окружения для production Flutter приложения

---

## Документация Flutter (внутри `jamiki_fund/`)

- **`jamiki_fund/README.md`** — быстрый старт по мобильному приложению
- **`jamiki_fund/GRADLE_JNI_FIX.md`** — устранение проблем сборки Android (Gradle/JDK/JNI)

---

## Структура документации

```
JAMIKIFUND/
├── README.md                    # Главный файл (начните отсюда)
├── DEPLOYMENT.md                # Руководство по деплою
├── PRODUCTION_CHECKLIST.md      # Чеклист для production
├── TECHNICAL_SPECIFICATION.md   # Техническая спецификация
├── REGENERATION_PROMPT.md       # Промпт для регенерации
├── DOCS_INDEX.md                # Этот файл (индекс документации)
├── backend/
│   └── env.production.example   # Пример конфигурации backend
└── jamiki_fund/
    └── env.production.example   # Пример конфигурации Flutter
```

---

## Быстрая навигация

### Для новых разработчиков:
1. Прочитайте [README.md](README.md)
2. Изучите [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md)
3. Следуйте инструкциям в README.md для локальной разработки

### Для деплоя в production:
1. Прочитайте [DEPLOYMENT.md](DEPLOYMENT.md)
2. Следуйте инструкциям пошагово
3. Используйте [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md) как чеклист

### Для понимания архитектуры:
1. Изучите [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md)
2. Изучите код в `backend/` и `jamiki_fund/`

---

## Обновление документации

Если вы обновляете документацию:
- Обновляйте соответствующие разделы в основных файлах
- Проверяйте ссылки между файлами
- Обновляйте этот индекс, если добавляете новые файлы

---

**Последнее обновление:** Все файлы объединены и структурированы для удобства использования.
