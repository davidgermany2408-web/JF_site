#!/bin/bash
# Автоматическое исправление сборки Flutter для проекта jamiki_fund
# Быстрое решение проблем с package_info_plus

set -e

echo "🔄 Автоматическое исправление сборки Flutter..."
echo "================================================"

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
cd "$PROJECT_ROOT"

echo "✓ Рабочая директория: $PROJECT_ROOT"

# Step 1: Flutter clean
echo ""
echo "1. Очищаем Flutter проект..."
flutter clean

# Step 2: Очистка кешей
echo ""
echo "2. Очищаем кеши..."

# Android
[ -d "android/.gradle" ] && rm -rf android/.gradle && echo "✓ Удален android/.gradle"
[ -d "android/app/build" ] && rm -rf android/app/build && echo "✓ Удален android/app/build"
[ -d "android/build" ] && rm -rf android/build && echo "✓ Удален android/build"

# Build artifacts
[ -d "build" ] && rm -rf build && echo "✓ Удален build/"
[ -d ".dart_tool" ] && rm -rf .dart_tool && echo "✓ Удален .dart_tool/"

# Step 3: Удаление и переустановка package_info_plus
echo ""
echo "3. Исправляем package_info_plus..."
flutter pub remove package_info_plus 2>/dev/null || true
flutter pub add package_info_plus:^8.0.0

# Step 4: Восстановление зависимостей
echo ""
echo "4. Восстанавливаем зависимости..."
flutter pub get

echo ""
echo "✅ Исправление завершено!"
echo ""
echo "Запуск проекта: flutter run -d 24117RN76E"








































