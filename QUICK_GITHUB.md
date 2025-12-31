# Быстрая загрузка в GitHub

## Вариант 1: Автоматический (рекомендуется)

1. **Установите Git** (если еще не установлен):
   - Скачайте с https://git-scm.com/download/win
   - Установите с настройками по умолчанию

2. **Запустите скрипт**:
   ```powershell
   .\setup-github.ps1
   ```

3. **Создайте репозиторий на GitHub**:
   - Зайдите на https://github.com/new
   - Название: `jamiki-fund` (или другое)
   - **НЕ** ставьте галочки на README, .gitignore, license
   - Нажмите "Create repository"

4. **Подключите и загрузите**:
   ```powershell
   git remote add origin https://github.com/YOUR_USERNAME/jamiki-fund.git
   git branch -M main
   git push -u origin main
   ```

## Вариант 2: Через GitHub Desktop

1. Скачайте GitHub Desktop: https://desktop.github.com/
2. Установите и войдите в аккаунт
3. File → Add Local Repository → выберите `D:\JAMIKIFUND`
4. Введите commit message: "Initial commit"
5. Нажмите "Commit to main"
6. Нажмите "Publish repository"
7. Выберите имя и нажмите "Publish repository"

## Вариант 3: Вручную

Если Git уже установлен:

```powershell
cd D:\JAMIKIFUND

# Инициализация
git init

# Настройка пользователя (если нужно)
git config --global user.name "Ваше Имя"
git config --global user.email "ваш@email.com"

# Добавление файлов
git add .

# Коммит
git commit -m "Initial commit: JamikiFund project"

# Создайте репозиторий на GitHub, затем:
git remote add origin https://github.com/YOUR_USERNAME/jamiki-fund.git
git branch -M main
git push -u origin main
```

## После загрузки

1. Проверьте, что все файлы загружены на GitHub
2. Теперь можно использовать Railway для деплоя:
   - В Railway выберите "Deploy from GitHub repo"
   - Выберите ваш репозиторий
   - Railway автоматически обнаружит Dockerfile

## Важно!

- Файлы `.env` **НЕ** загружаются (они в .gitignore)
- Виртуальные окружения Python **НЕ** загружаются
- Build файлы Flutter **НЕ** загружаются
- Загруженные изображения/видео **НЕ** загружаются

Это нормально и правильно для безопасности и размера репозитория.

