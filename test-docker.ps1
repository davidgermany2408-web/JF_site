# Скрипт для тестирования Docker образа локально

Write-Host "=== Тестирование Docker образа ===" -ForegroundColor Green
Write-Host ""

# Остановка и удаление старых контейнеров
Write-Host "Остановка старых контейнеров..." -ForegroundColor Yellow
docker stop jamiki-fund-test 2>$null
docker rm jamiki-fund-test 2>$null

# Сборка образа
Write-Host "Сборка Docker образа..." -ForegroundColor Yellow
docker build -t jamiki-fund-backend .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка сборки!" -ForegroundColor Red
    exit 1
}

Write-Host "Образ успешно собран!" -ForegroundColor Green
Write-Host ""

# Запуск контейнера
Write-Host "Запуск контейнера на порту 8000..." -ForegroundColor Yellow
docker run -d `
    --name jamiki-fund-test `
    -p 8000:8000 `
    -e ENVIRONMENT=production `
    jamiki-fund-backend

if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка запуска контейнера!" -ForegroundColor Red
    exit 1
}

Write-Host "Контейнер запущен!" -ForegroundColor Green
Write-Host ""
Write-Host "Ожидание запуска приложения (10 секунд)..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Проверка работы
Write-Host "Проверка работы приложения..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000" -UseBasicParsing -TimeoutSec 5
    Write-Host "✅ Приложение работает! Статус: $($response.StatusCode)" -ForegroundColor Green
    Write-Host ""
    Write-Host "Приложение доступно по адресу: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "API доступно по адресу: http://localhost:8000/api/v1" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Для остановки контейнера выполните:" -ForegroundColor Yellow
    Write-Host "  docker stop jamiki-fund-test" -ForegroundColor White
    Write-Host "  docker rm jamiki-fund-test" -ForegroundColor White
} catch {
    Write-Host "⚠️ Не удалось подключиться к приложению" -ForegroundColor Yellow
    Write-Host "Проверьте логи: docker logs jamiki-fund-test" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Просмотр логов (Ctrl+C для выхода):" -ForegroundColor Yellow
docker logs -f jamiki-fund-test
