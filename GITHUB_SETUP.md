# Инструкция по загрузке проекта в GitHub

## Шаг 1: Установка Git (если не установлен)

1. Скачайте Git с https://git-scm.com/download/win
2. Установите с настройками по умолчанию
3. Перезапустите терминал

## Шаг 2: Инициализация Git репозитория

Откройте PowerShell или Command Prompt в папке проекта и выполните:

```powershell
cd D:\JAMIKIFUND

# Инициализация репозитория
git init

# Настройка пользователя (если еще не настроено)
git config --global user.name "Ваше Имя"
git config --global user.email "ваш@email.com"
```

## Шаг 3: Добавление файлов

```powershell
# Добавить все файлы
git add .

# Проверить, что будет добавлено
git status
```

## Шаг 4: Первый коммит

```powershell
git commit -m "Initial commit: JamikiFund project with FastAPI backend and Flutter app"
```

## Шаг 5: Создание репозитория на GitHub

1. Зайдите на https://github.com
2. Войдите в аккаунт (или создайте новый)
3. Нажмите **"+"** в правом верхнем углу → **"New repository"**
4. Заполните:
   - **Repository name**: `jamiki-fund` (или другое имя)
   - **Description**: "Crowdfunding platform with FastAPI backend and Flutter mobile app"
   - **Visibility**: Public или Private (на ваше усмотрение)
   - **НЕ** ставьте галочки на "Add a README file", "Add .gitignore", "Choose a license" (у нас уже есть файлы)
5. Нажмите **"Create repository"**

## Шаг 6: Подключение к GitHub и загрузка

После создания репозитория GitHub покажет инструкции. Выполните:

```powershell
# Добавить remote (замените YOUR_USERNAME на ваш GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/jamiki-fund.git

# Переименовать ветку в main (если нужно)
git branch -M main

# Загрузить код на GitHub
git push -u origin main
```

Если GitHub запросит авторизацию:
- Используйте Personal Access Token (не пароль)
- Создайте токен: GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token
- Права: `repo` (полный доступ к репозиториям)

## Альтернативный способ через GitHub Desktop

1. Скачайте GitHub Desktop: https://desktop.github.com/
2. Установите и войдите в аккаунт
3. File → Add Local Repository → выберите папку `D:\JAMIKIFUND`
4. Введите commit message и нажмите "Commit to main"
5. Publish repository → выберите имя и нажмите "Publish repository"

## После загрузки

1. Проверьте, что все файлы загружены на GitHub
2. Обновите `.env` файлы, если нужно (они в .gitignore, поэтому не загрузятся)
3. Теперь можно использовать Railway для деплоя:
   - В Railway выберите "Deploy from GitHub repo"
   - Выберите ваш репозиторий
   - Railway автоматически обнаружит Dockerfile

## Важно!

- Файлы `.env` не загружаются в GitHub (они в .gitignore)
- Виртуальные окружения Python (`venv/`, `venv311/`) не загружаются
- Build файлы Flutter не загружаются
- Загруженные изображения и видео в `backend/uploads/` не загружаются (можно добавить `.gitkeep` файлы для сохранения структуры папок)

## Добавление .gitkeep для пустых папок

Если хотите сохранить структуру папок uploads:

```powershell
New-Item -Path "backend\uploads\images\.gitkeep" -ItemType File -Force
New-Item -Path "backend\uploads\videos\.gitkeep" -ItemType File -Force
git add backend/uploads/
git commit -m "Add .gitkeep files for uploads directories"
```

