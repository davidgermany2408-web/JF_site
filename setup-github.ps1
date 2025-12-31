# Скрипт для настройки и загрузки проекта в GitHub

Write-Host "=== Настройка GitHub репозитория ===" -ForegroundColor Green
Write-Host ""

# Проверка установки Git
Write-Host "Проверка установки Git..." -ForegroundColor Yellow
try {
    $gitVersion = git --version
    Write-Host "✅ Git установлен: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git не установлен!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Установите Git с https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "После установки перезапустите этот скрипт" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Проверка, инициализирован ли репозиторий
if (Test-Path ".git") {
    Write-Host "✅ Git репозиторий уже инициализирован" -ForegroundColor Green
} else {
    Write-Host "Инициализация Git репозитория..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Репозиторий инициализирован" -ForegroundColor Green
}

Write-Host ""

# Проверка настроек пользователя
Write-Host "Проверка настроек Git пользователя..." -ForegroundColor Yellow
$userName = git config user.name
$userEmail = git config user.email

if (-not $userName -or -not $userEmail) {
    Write-Host "⚠️ Настройки пользователя не заданы" -ForegroundColor Yellow
    Write-Host ""
    $setUser = Read-Host "Хотите настроить сейчас? (y/n)"
    if ($setUser -eq "y" -or $setUser -eq "Y") {
        $name = Read-Host "Введите ваше имя"
        $email = Read-Host "Введите ваш email"
        git config --global user.name $name
        git config --global user.email $email
        Write-Host "✅ Настройки сохранены" -ForegroundColor Green
    }
} else {
    Write-Host "✅ Пользователь: $userName <$userEmail>" -ForegroundColor Green
}

Write-Host ""

# Создание .gitkeep файлов для uploads
Write-Host "Создание структуры папок uploads..." -ForegroundColor Yellow
if (-not (Test-Path "backend\uploads\images\.gitkeep")) {
    New-Item -Path "backend\uploads\images\.gitkeep" -ItemType File -Force | Out-Null
    Write-Host "✅ Создан backend\uploads\images\.gitkeep" -ForegroundColor Green
}
if (-not (Test-Path "backend\uploads\videos\.gitkeep")) {
    New-Item -Path "backend\uploads\videos\.gitkeep" -ItemType File -Force | Out-Null
    Write-Host "✅ Создан backend\uploads\videos\.gitkeep" -ForegroundColor Green
}

Write-Host ""

# Добавление файлов
Write-Host "Добавление файлов в Git..." -ForegroundColor Yellow
git add .
Write-Host "✅ Файлы добавлены" -ForegroundColor Green

Write-Host ""

# Проверка статуса
Write-Host "Статус репозитория:" -ForegroundColor Yellow
git status --short

Write-Host ""

# Создание коммита
$hasChanges = git diff --cached --quiet
if (-not $hasChanges) {
    Write-Host "Нет изменений для коммита" -ForegroundColor Yellow
} else {
    Write-Host "Создание коммита..." -ForegroundColor Yellow
    git commit -m "Initial commit: JamikiFund project with FastAPI backend and Flutter app"
    Write-Host "✅ Коммит создан" -ForegroundColor Green
}

Write-Host ""
Write-Host "=== Следующие шаги ===" -ForegroundColor Green
Write-Host ""
Write-Host "1. Создайте репозиторий на GitHub:" -ForegroundColor Yellow
Write-Host "   https://github.com/new" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. После создания репозитория выполните:" -ForegroundColor Yellow
Write-Host "   git remote add origin https://github.com/YOUR_USERNAME/jamiki-fund.git" -ForegroundColor Cyan
Write-Host "   git branch -M main" -ForegroundColor Cyan
Write-Host "   git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "Или используйте GitHub Desktop для визуального интерфейса" -ForegroundColor Yellow
Write-Host ""

