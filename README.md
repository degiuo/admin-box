# 📦 AdminBox

Внутренний веб-сервис для централизованного хранения паролей, доступов, файлов и инструкций IT-отдела. 
Позволяет искать сотрудников и сервисы, управлять паролями, ролями и подписками, а также загружать данные из CSV.

## 🛠 Стек технологий

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2.0, Alembic
- **База данных:** PostgreSQL 16
- **Frontend:** Jinja2, HTML/CSS (тёмная тема, Bootstrap-сетка)
- **Аутентификация:** JWT (python-jose), bcrypt, cookie-based (`httpOnly`)
- **Инфраструктура:** Docker, Docker Compose
- **Прочее:** python-multipart (загрузка файлов), pydantic-settings, python-dotenv

## 🗄️ Архитектура базы данных

- `employees` — сотрудники (ФИО, должность, отдел, контакты)
- `assets` — сервисы и оборудование (название, тип, IP, заметки)
- `credentials` — пароли и доступы (связующая таблица с `asset_id` и `employee_id`)
- `instructions` — инструкции и памятки (заголовок, текст, категория)
- `subscriptions` — подписки и напоминания (срок, контакты, статус уведомления)
- `users` — пользователи системы (логин, хэш пароля, роль, `is_active`)

## 🔐 Безопасность и роли

- **Аутентификация:** вход по логину/паролю, JWT в `httpOnly` cookie.
- **Роли:** `admin` (полный доступ), `user` (видит только свой профиль с доступами).
- **Защита эндпоинтов:** через зависимости FastAPI (`require_admin`, `require_auth`).
- **Мягкое удаление (soft delete):** записи помечаются `is_deleted = True` и могут быть восстановлены из корзины в течение 7 дней.
- **Каскадное удаление:** при удалении сотрудника/сервиса удаляются связанные пароли.

## 🚀 Запуск (локальная разработка)

1. Скопировать `.env.example` в `.env` и заполнить переменные.
2. Установить зависимости:
```bash
pip install -r requirements.txt
```
3. Запустить базу:
```bash
docker compose up -d db
```
4. Применить миграции:
```bash
python -m alembic upgrade head
```
5. Запустить приложение:
```bash
uvicorn app.main:app --reload
```
6. Создать первых админов (одноразово):
```text
GET http://localhost:8000/setup-admins
```
7. Открыть в браузере: http://localhost:8000

## 📂 Структура проекта

```text
admin-box/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── worker.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── deps.py
│   │   ├── security.py
│   │   ├── mailer.py
│   │   └── templating.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── employees.py
│   │   ├── assets.py
│   │   ├── credentials.py
│   │   ├── profiles.py
│   │   ├── pages.py
│   │   └── subscriptions.py
│   ├── templates/
│   │   ├── index.html
│   │   ├── results.html
│   │   ├── profile.html
│   │   ├── add.html
│   │   ├── upload-csv.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── trash.html
│   │   ├── edit.html
│   │   ├── subscriptions.html
│   │   ├── subscription_form.html
│   │   └── users.html
│   └── static/
│       └── swagger/
└── .venv/
```

## 🧩 Возможности (MVP)

- ✅ Единый поиск по сотрудникам и сервисам (AJAX, без перезагрузки).
- ✅ Карточка сотрудника/сервиса со всеми паролями.
- ✅ Кнопки «Показать/Скрыть» и «Скопировать» пароль.
- ✅ Ручное добавление сотрудников, сервисов и паролей.
- ✅ Загрузка CSV с обработкой кодировок (UTF-8 / cp1251).
- ✅ Регистрация и вход (JWT, роли).
- ✅ Мягкое удаление, корзина, восстановление и окончательное удаление.
- ✅ Редактирование сотрудников, сервисов и паролей.
- ✅ Управление ролями пользователей.
- ✅ Страница «Подписки» с напоминаниями (воркер + тестовый режим почты).
- ✅ Проверка здоровья сервера (`/health`).

## 📌 Планы на будущее (Альфа)

- [ ] Шифрование паролей в БД (Fernet).
- [ ] Реальная отправка уведомлений (Email SMTP, Telegram-бот, Битрикс24).
- [ ] Деплой на Ubuntu-сервер (Nginx + HTTPS + ограничение по IP).
- [ ] `cron` для бэкапов БД и запуска воркера.
- [ ] Рефакторинг в модульный монолит.