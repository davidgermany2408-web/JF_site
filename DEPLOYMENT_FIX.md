# Исправление проблемы сборки на Railway

## Проблема

Railway пытался скопировать `backend/start.sh`, но контекст сборки был неправильным.

## Решение

1. **Обновлен `railway.json`** - добавлен `buildContext: "backend"`:
   ```json
   {
     "build": {
       "builder": "DOCKERFILE",
       "dockerfilePath": "backend/Dockerfile",
       "buildContext": "backend"  // ← Добавлено
     }
   }
   ```

2. **Исправлен `backend/Dockerfile`**:
   - Убраны абсолютные пути к файлам
   - Все пути теперь относительные (контекст сборки = папка backend)
   - `entrypoint.sh` теперь используется как `./entrypoint.sh`

## Что это значит

Теперь Railway будет:
- Использовать `backend/` как контекст сборки
- Находить все файлы в этой папке
- Правильно копировать `entrypoint.sh`, `requirements.txt` и другие файлы

## Проверка

После следующего деплоя сборка должна пройти успешно.

