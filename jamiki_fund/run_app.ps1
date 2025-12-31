# Скрипт для запуска Flutter приложения
# Использование: .\run_app.ps1

Write-Host "Запуск Flutter приложения..." -ForegroundColor Green

# Переход в директорию проекта
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Проверка наличия pubspec.yaml
if (-not (Test-Path "pubspec.yaml")) {
    Write-Host "Ошибка: pubspec.yaml не найден!" -ForegroundColor Red
    Write-Host "Убедитесь, что вы находитесь в директории проекта jamiki_fund" -ForegroundColor Yellow
    exit 1
}

# Проверка подключенных устройств
Write-Host "`nПроверка подключенных устройств..." -ForegroundColor Cyan
flutter devices

# Запуск приложения
Write-Host "`nЗапуск приложения на устройстве 24117RN76E..." -ForegroundColor Green
flutter run -d 24117RN76E
































