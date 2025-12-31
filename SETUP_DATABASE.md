# Быстрая настройка баз данных

## ✅ Что уже сделано

1. ✅ PostgreSQL/SQLite настроен для бэкенда
2. ✅ SQLite настроен для мобильного приложения
3. ✅ StorageService обновлен для использования SQLite
4. ✅ Созданы модели БД и сервисы

## 🚀 Быстрый старт

### Бэкенд

1. **Установите зависимости:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Настройте БД (опционально):**
   - По умолчанию используется SQLite (автоматически)
   - Для PostgreSQL создайте `.env` файл:
   ```env
   DATABASE_URL=postgresql://user:password@localhost:5432/jamikifund
   ```

3. **Запустите:**
```bash
uvicorn main:app --reload
```

База данных создастся автоматически при первом запуске.

### Мобильное приложение

1. **Установите зависимости:**
```bash
cd jamiki_fund
flutter pub get
```

2. **Запустите:**
```bash
flutter run
```

SQLite база данных создастся автоматически при первом запуске.

## 📝 Важные замечания

- **Обратная совместимость**: Код поддерживает работу без БД (in-memory для бэкенда, SharedPreferences для мобильного)
- **Автоматическая миграция**: Данные из SharedPreferences автоматически мигрируют в SQLite
- **Производительность**: SQLite значительно быстрее SharedPreferences для больших объемов данных

## 🔧 Настройка PostgreSQL (для production)

1. Установите PostgreSQL
2. Создайте базу данных:
```sql
CREATE DATABASE jamikifund;
```
3. Создайте файл `backend/.env`:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/jamikifund
```

## 📚 Подробная документация

См. `MIGRATION_GUIDE.md` для полной документации.

