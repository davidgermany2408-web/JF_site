# Конфигурация для запуска Maestro тестов для JamikiFund

# 1. Установка Maestro CLI (выполнить в терминале):
# curl -s "https://get.maestro.mobile.dev" | bash

# 2. Сборка APK приложения для тестирования на эмуляторе/устройстве:
# flutter build apk --debug

# 3. Установка приложения на запущенный эмулятор:
# adb install build/app/outputs/flutter-apk/app-debug.apk

# 4. Запуск всех тестов Maestro:
# maestro test .maestro/

# 5. Запуск конкретного сценария:
# maestro test .maestro/jamikifund_flow.yaml
# maestro test .maestro/volunteer_flow.yaml

# 6. Запись нового теста (Interactive recording):
# maestro record
