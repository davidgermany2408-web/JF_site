# Быстрое исправление несовместимости версий SDK для Windows

Write-Host "🔧 Исправление несовместимости версий SDK..." -ForegroundColor Cyan

# Проверяем текущую версию Dart
$dartVersion = dart --version 2>&1
Write-Host "Версия Dart SDK: $dartVersion" -ForegroundColor Yellow

# Обновляем pubspec.yaml для совместимости с Dart 3.5.3
Write-Host "Понижаем версию google_sign_in до совместимой..." -ForegroundColor Yellow

# Удаляем старую версию
flutter pub remove google_sign_in 2>$null

# Добавляем совместимую версию
flutter pub add google_sign_in:^6.2.2

# Получаем зависимости
Write-Host "Восстанавливаем зависимости..." -ForegroundColor Yellow
flutter pub get

Write-Host "✅ Исправление завершено!" -ForegroundColor Green
Write-Host ""
Write-Host "Теперь можно запустить: flutter run -d 24117RN76E" -ForegroundColor Cyan








































