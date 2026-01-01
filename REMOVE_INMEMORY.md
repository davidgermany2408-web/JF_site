# Удаление in-memory хранилища

## ✅ Что уже сделано

1. ✅ Удалены объявления словарей (projects, comments_by_project, users, etc.)
2. ✅ Удалена функция _seed()
3. ✅ Обновлены основные эндпоинты:
   - ✅ list_projects
   - ✅ get_project
   - ✅ create_project
   - ✅ add_comment
   - ✅ list_comments
   - ✅ like_project
   - ✅ unlike_project
   - ✅ support_project
   - ✅ approve_project
   - ✅ reject_project
   - ✅ get_pending_projects

## ⚠️ Что еще нужно обновить

1. ⚠️ admin_panel - полностью переписать для работы с БД
2. ⚠️ register, login, get_profile, list_users - обновить для работы с БД
3. ⚠️ delete_project_admin - обновить для работы с БД
4. ⚠️ update_project_admin - обновить для работы с БД
5. ⚠️ delete_comment_admin - обновить для работы с БД
6. ⚠️ root endpoint - обновить для работы с БД

## 🔧 Ручное обновление

После автоматических изменений нужно вручную проверить и обновить оставшиеся эндпоинты, которые еще используют `projects`, `users`, `comments_by_project`, `likes_by_project`, `donations_by_project`, `user_sessions`.

## 📝 Проверка

После обновления выполните:
```bash
grep -r "projects\[" backend/main.py
grep -r "users\[" backend/main.py
grep -r "comments_by_project" backend/main.py
grep -r "likes_by_project" backend/main.py
grep -r "donations_by_project" backend/main.py
grep -r "user_sessions" backend/main.py
```

Все эти ссылки должны быть удалены.

