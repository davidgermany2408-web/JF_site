#!/bin/bash
# Быстрое исправление несовместимости версий SDK

echo "🔧 Исправление несовместимости версий SDK..."

# Проверяем текущую версию Dart
DART_VERSION=$(dart --version 2>&1 | grep -oP 'version \K[0-9]+\.[0-9]+' || echo "unknown")
echo "Текущая версия Dart SDK: $DART_VERSION"

# Обновляем pubspec.yaml для совместимости с Dart 3.5.3
echo "Понижаем версию google_sign_in до совместимой..."

# Удаляем старую версию
flutter pub remove google_sign_in 2>/dev/null || true

# Добавляем совместимую версию
flutter pub add google_sign_in:^6.2.2

# Получаем зависимости
echo "Восстанавливаем зависимости..."
flutter pub get

echo "✅ Исправление завершено!"
echo ""
echo "Теперь можно запустить: flutter run -d 24117RN76E"








































