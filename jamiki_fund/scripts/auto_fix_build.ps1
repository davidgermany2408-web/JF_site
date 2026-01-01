# Автоматическое исправление сборки Flutter для Windows
# Быстрое решение проблем с package_info_plus

$ErrorActionPreference = "Stop"

Write-Host "🔄 Автоматическое исправление сборки Flutter..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

$PROJECT_ROOT = Get-Location
Write-Host "✓ Рабочая директория: $PROJECT_ROOT" -ForegroundColor Green

# Step 1: Flutter clean
Write-Host ""
Write-Host "1. Очищаем Flutter проект..." -ForegroundColor Yellow
flutter clean

# Step 2: Очистка кешей
Write-Host ""
Write-Host "2. Очищаем кеши..." -ForegroundColor Yellow

if (Test-Path "android\.gradle") {
    Remove-Item -Recurse -Force android\.gradle -ErrorAction SilentlyContinue
    Write-Host "✓ Удален android\.gradle" -ForegroundColor Green
}

if (Test-Path "android\app\build") {
    Remove-Item -Recurse -Force android\app\build -ErrorAction SilentlyContinue
    Write-Host "✓ Удален android\app\build" -ForegroundColor Green
}

if (Test-Path "android\build") {
    Remove-Item -Recurse -Force android\build -ErrorAction SilentlyContinue
    Write-Host "✓ Удален android\build" -ForegroundColor Green
}

if (Test-Path "build") {
    Remove-Item -Recurse -Force build -ErrorAction SilentlyContinue
    Write-Host "✓ Удален build\" -ForegroundColor Green
}

if (Test-Path ".dart_tool") {
    Remove-Item -Recurse -Force .dart_tool -ErrorAction SilentlyContinue
    Write-Host "✓ Удален .dart_tool\" -ForegroundColor Green
}

# Step 3: Исправление package_info_plus
Write-Host ""
Write-Host "3. Исправляем package_info_plus..." -ForegroundColor Yellow
flutter pub remove package_info_plus 2>$null
flutter pub add package_info_plus:^8.0.0

# Step 4: Восстановление зависимостей
Write-Host ""
Write-Host "4. Восстанавливаем зависимости..." -ForegroundColor Yellow
flutter pub get

Write-Host ""
Write-Host "✅ Исправление завершено!" -ForegroundColor Green
Write-Host ""
Write-Host "Запуск проекта: flutter run -d 24117RN76E" -ForegroundColor Cyan








































