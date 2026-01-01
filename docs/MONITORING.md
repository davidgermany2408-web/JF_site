# 📊 Мониторинг и логирование

## ✅ Реализовано

### Логирование
- ✅ Структурированное логирование с ротацией файлов
- ✅ Консольный вывод
- ✅ Настраиваемый уровень логирования
- ✅ Форматирование с информацией о файле и строке

### Error Tracking (Sentry)
- ✅ Интеграция Sentry для отслеживания ошибок
- ✅ Поддержка FastAPI и SQLAlchemy
- ✅ Настраиваемый sample rate для производительности

### Health Checks
- ✅ Улучшенный `/health` endpoint
- ✅ Проверка БД и Redis
- ✅ Детальная информация о статусе

---

## 🔧 Настройка

### Логирование

#### Переменные окружения:

```env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE=logs/app.log
LOG_MAX_BYTES=10485760  # 10MB
LOG_BACKUP_COUNT=5
```

#### Структура логов:

```
logs/
  app.log          # Текущий лог
  app.log.1        # Ротация 1
  app.log.2        # Ротация 2
  ...
```

### Sentry (Error Tracking)

#### Установка:

```bash
pip install sentry-sdk[fastapi]
```

#### Настройка в Railway:

```env
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
SENTRY_ENABLED=True
ENVIRONMENT=production
```

#### Получение DSN:

1. Зарегистрируйтесь на [sentry.io](https://sentry.io)
2. Создайте проект (выберите FastAPI)
3. Скопируйте DSN из настроек проекта

---

## 📈 Мониторинг

### Health Check

```bash
curl https://your-domain.com/health
```

**Ответ:**
```json
{
  "status": "healthy",
  "service": "jamiki-fund-backend",
  "database": "connected",
  "redis": "connected"
}
```

### Логи

#### Просмотр логов в Railway:
1. Откройте ваш сервис в Railway Dashboard
2. Перейдите в раздел "Logs"
3. Фильтруйте по уровню (INFO, ERROR, WARNING)

#### Локальный просмотр:
```bash
# Последние 100 строк
tail -n 100 logs/app.log

# Поиск ошибок
grep ERROR logs/app.log

# Мониторинг в реальном времени
tail -f logs/app.log
```

### Sentry Dashboard

1. Откройте [sentry.io](https://sentry.io)
2. Перейдите в ваш проект
3. Просматривайте:
   - Ошибки в реальном времени
   - Статистику по ошибкам
   - Stack traces
   - Контекст ошибок (пользователь, запрос, окружение)

---

## 🎯 Рекомендации

### Уровни логирования:

- **DEBUG**: Детальная информация для разработки
- **INFO**: Общая информация о работе приложения
- **WARNING**: Предупреждения (не критичные)
- **ERROR**: Ошибки, требующие внимания
- **CRITICAL**: Критические ошибки

### Настройка для production:

```env
LOG_LEVEL=INFO
SENTRY_ENABLED=True
ENVIRONMENT=production
```

### Настройка для разработки:

```env
LOG_LEVEL=DEBUG
SENTRY_ENABLED=False
ENVIRONMENT=development
```

---

## 🔍 Troubleshooting

### Логи не создаются

1. Проверьте права на запись в директорию `logs/`
2. Убедитесь, что `LOG_FILE` указан правильно
3. Проверьте логи Railway на наличие ошибок

### Sentry не работает

1. Проверьте `SENTRY_DSN` в переменных окружения
2. Убедитесь, что `sentry-sdk[fastapi]` установлен
3. Проверьте логи приложения на наличие ошибок инициализации

---

## 📝 Примеры использования

### Логирование в коде:

```python
import logging

logger = logging.getLogger(__name__)

# Разные уровни
logger.debug("Детальная информация")
logger.info("Общая информация")
logger.warning("Предупреждение")
logger.error("Ошибка", exc_info=True)  # С stack trace
logger.critical("Критическая ошибка")
```

### Отправка в Sentry вручную:

```python
import sentry_sdk

# Захват исключения
try:
    # код
except Exception as e:
    sentry_sdk.capture_exception(e)
    raise

# Захват сообщения
sentry_sdk.capture_message("Важное событие", level="warning")
```

---

## ✅ Чеклист

- [ ] Логирование настроено
- [ ] Файлы логов создаются
- [ ] Sentry DSN установлен (опционально)
- [ ] Health check работает
- [ ] Мониторинг настроен в Railway



## ✅ Реализовано

### Логирование
- ✅ Структурированное логирование с ротацией файлов
- ✅ Консольный вывод
- ✅ Настраиваемый уровень логирования
- ✅ Форматирование с информацией о файле и строке

### Error Tracking (Sentry)
- ✅ Интеграция Sentry для отслеживания ошибок
- ✅ Поддержка FastAPI и SQLAlchemy
- ✅ Настраиваемый sample rate для производительности

### Health Checks
- ✅ Улучшенный `/health` endpoint
- ✅ Проверка БД и Redis
- ✅ Детальная информация о статусе

---

## 🔧 Настройка

### Логирование

#### Переменные окружения:

```env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE=logs/app.log
LOG_MAX_BYTES=10485760  # 10MB
LOG_BACKUP_COUNT=5
```

#### Структура логов:

```
logs/
  app.log          # Текущий лог
  app.log.1        # Ротация 1
  app.log.2        # Ротация 2
  ...
```

### Sentry (Error Tracking)

#### Установка:

```bash
pip install sentry-sdk[fastapi]
```

#### Настройка в Railway:

```env
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
SENTRY_ENABLED=True
ENVIRONMENT=production
```

#### Получение DSN:

1. Зарегистрируйтесь на [sentry.io](https://sentry.io)
2. Создайте проект (выберите FastAPI)
3. Скопируйте DSN из настроек проекта

---

## 📈 Мониторинг

### Health Check

```bash
curl https://your-domain.com/health
```

**Ответ:**
```json
{
  "status": "healthy",
  "service": "jamiki-fund-backend",
  "database": "connected",
  "redis": "connected"
}
```

### Логи

#### Просмотр логов в Railway:
1. Откройте ваш сервис в Railway Dashboard
2. Перейдите в раздел "Logs"
3. Фильтруйте по уровню (INFO, ERROR, WARNING)

#### Локальный просмотр:
```bash
# Последние 100 строк
tail -n 100 logs/app.log

# Поиск ошибок
grep ERROR logs/app.log

# Мониторинг в реальном времени
tail -f logs/app.log
```

### Sentry Dashboard

1. Откройте [sentry.io](https://sentry.io)
2. Перейдите в ваш проект
3. Просматривайте:
   - Ошибки в реальном времени
   - Статистику по ошибкам
   - Stack traces
   - Контекст ошибок (пользователь, запрос, окружение)

---

## 🎯 Рекомендации

### Уровни логирования:

- **DEBUG**: Детальная информация для разработки
- **INFO**: Общая информация о работе приложения
- **WARNING**: Предупреждения (не критичные)
- **ERROR**: Ошибки, требующие внимания
- **CRITICAL**: Критические ошибки

### Настройка для production:

```env
LOG_LEVEL=INFO
SENTRY_ENABLED=True
ENVIRONMENT=production
```

### Настройка для разработки:

```env
LOG_LEVEL=DEBUG
SENTRY_ENABLED=False
ENVIRONMENT=development
```

---

## 🔍 Troubleshooting

### Логи не создаются

1. Проверьте права на запись в директорию `logs/`
2. Убедитесь, что `LOG_FILE` указан правильно
3. Проверьте логи Railway на наличие ошибок

### Sentry не работает

1. Проверьте `SENTRY_DSN` в переменных окружения
2. Убедитесь, что `sentry-sdk[fastapi]` установлен
3. Проверьте логи приложения на наличие ошибок инициализации

---

## 📝 Примеры использования

### Логирование в коде:

```python
import logging

logger = logging.getLogger(__name__)

# Разные уровни
logger.debug("Детальная информация")
logger.info("Общая информация")
logger.warning("Предупреждение")
logger.error("Ошибка", exc_info=True)  # С stack trace
logger.critical("Критическая ошибка")
```

### Отправка в Sentry вручную:

```python
import sentry_sdk

# Захват исключения
try:
    # код
except Exception as e:
    sentry_sdk.capture_exception(e)
    raise

# Захват сообщения
sentry_sdk.capture_message("Важное событие", level="warning")
```

---

## ✅ Чеклист

- [ ] Логирование настроено
- [ ] Файлы логов создаются
- [ ] Sentry DSN установлен (опционально)
- [ ] Health check работает
- [ ] Мониторинг настроен в Railway



