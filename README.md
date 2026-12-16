# 🎯 AdminBox: Мой план

---

## 🟢 Блок 1: Фундамент
*Цель: Поднять пустые контейнеры и убедиться, что Docker работает.*

- [x] Создать папку `adminbox` и открыть в VS Code.
- [x] Создать `.gitignore` (добавить `.env`, `__pycache__`, `*.pyc`).
- [x] Создать `requirements.txt` (список зависимостей).
- [x] Создать `Dockerfile` (с флагом `--reload` для разработки).
- [x] Создать `.env` (пароли для БД и `SECRET_KEY`).
- [x] Создать `docker-compose.yml` (сервисы `db` и `app`).
- [x] Создать папку `app` и внутри пустой `main.py` (с простым эндпоинтом `/`).
- [x] Запустить `docker compose up -d --build`.
- [x] Открыть `http://localhost:8000/docs` и увидеть Swagger UI.

---

## 🔵 Блок 2: Модели данных
*Цель: Описать 6 таблиц и создать их в базе.*

- [x] Создать `app/database.py` (подключение к PostgreSQL).
- [x] Создать `app/models.py`.
- [x] Написать модель `Employee` (id, full_name, position, department, phone, email).
- [x] Написать модель `Asset` (id, name, type, ip_address, notes).
- [x] Написать модель `Credential` (id, asset_id, employee_id, login, password, notes). Прописать связи.
- [x] Написать модель `Instruction` (id, title, content, category).
- [x] Написать модель `User` (id, username, password_hash).
- [x] Написать модель `Subscription` (id, name, service_url, expires_at, notify_days_before, contact_info, notes).
- [x] Инициализировать Alembic (`alembic init alembic`).
- [x] Настроить `alembic/env.py` (подключить модели).
- [x] Создать миграцию (`alembic revision --autogenerate -m "create tables"`).
- [x] Применить миграцию (`alembic upgrade head`).
- [x] Зайти в базу через `docker exec` и проверить, что таблицы есть (`\dt`).

---

## 🟡 Блок 3: Загрузка данных
*Цель: Читать CSV и складывать данные в базу.*

- [x] Написать эндпоинт `POST /employees` (создание сотрудника).
- [x] Написать эндпоинт `POST /assets` (создание сервиса/оборудования).
- [x] Написать эндпоинт `POST /credentials` (связывание пароля, сотрудника и сервиса).
- [x] Написать эндпоинты `GET /employees`, `GET /assets`, `GET /credentials` для проверки.
- [x] Проверить в Swagger, что данные сохраняются в базу.

---

## 🟣 Блок 4: API для поиска
*Цель: Найти нужную информацию.*

- [x] Написать эндпоинт `GET /search?q=...` (единый поиск по ФИО и названию).
- [x] Проверить в Swagger, что поиск работает.

---

## 🟠 Блок 5: Веб-интерфейс
*Цель: Пользоваться без Swagger.*

- [x] Настроить Jinja2 в `main.py` (папка `templates`).
- [x] Создать `index.html` (подключить Bootstrap).
- [x] Главная страница с формой поиска.
- [x] Страница результатов поиска.
- [x] Страница карточки (кнопка «Показать пароль» через AJAX).
- [x] Страница Drag & Drop для загрузки CSV.

---

## 🔴 Блок 6: Безопасность и Деплой
*Цель: Поставить на сервер безопасно.*

- [ ] Добавить JWT-авторизацию (`/auth/login`).
- [ ] Закрыть все эндпоинты проверкой токена.
- [ ] Добавить шифрование паролей (Fernet).
- [ ] Настроить Nginx (HTTPS и ограничение по IP).
- [ ] Перенести проект на Ubuntu-сервер.
- [ ] Настроить `cron` для бэкапа БД.

---

## 📧 Блок 7: Напоминания по подпискам
*Цель: Следить за сроками оплаты подписок (антивирусы, лицензии 1С, домены и т.д.) и получать уведомления.*

- [ ] Добавить страницу «Подписки» в веб-интерфейс (список с датами окончания).
- [ ] Написать эндпоинт `POST /subscriptions` (добавление подписки: название, дата окончания, за сколько дней напомнить, куда отправить уведомление).
- [ ] Написать скрипт-воркер `check_subscriptions.py`, который раз в день проверяет базу.
- [ ] Настроить отправку уведомлений в Telegram (через бота).
- [ ] Настроить отправку уведомлений на Email (через SMTP).
- [ ] (Опционально) Настроить интеграцию с Битрикс24 (через вебхуки).
- [ ] Добавить `cron` на сервере для ежедневного запуска воркера.

---

## 📂 Текущая структура проекта

```text
admin-box/
├── .env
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
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── deps.py
│   │   ├── security.py
│   │   └── templating.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── employees.py
│   │   ├── assets.py
│   │   ├── credentials.py
│   │   ├── profiles.py
│   │   └── pages.py
│   └── templates/
│       ├── index.html
│       ├── results.html
│       ├── profile.html
│       ├── add.html
│       ├── upload-csv.html
│       ├── login.html
│       └── register.html
└── .venv/
```

## 📂 Будущая структура проекта

```text
admin-box/
│
├── .env
├── .gitignore
├── docker-compose.yml
├── requirements.txt
│
├── app/
│   ├── __init__.py
│   ├── main.py                 # Собирает приложение, подключает роутеры и шаблоны
│   │
│   ├── core/                   # Ядро (общее для всех модулей)
│   │   ├── __init__.py
│   │   ├── config.py           # Настройки (чтение .env)
│   │   ├── database.py         # Подключение к БД (SessionLocal, Base)
│   │   └── security.py         # JWT, хэширование паролей (позже)
│   │
│   ├── modules/                # Папка со всеми модулями (бизнес-логика)
│   │   │
│   │   ├── employees/          # Модуль "Сотрудники"
│   │   │   ├── __init__.py
│   │   │   ├── models.py       # Модель Employee
│   │   │   ├── schemas.py      # Pydantic-схемы
│   │   │   ├── router.py       # Эндпоинты (API для сотрудников)
│   │   │   └── templates/      # HTML для сотрудников
│   │   │       └── employee_card.html
│   │   │
│   │   ├── assets/             # Модуль "Оборудование/Сервисы"
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── router.py
│   │   │   └── templates/
│   │   │
│   │   ├── credentials/        # Модуль "Пароли"
│   │   │   ├── __init__.py
│   │   │   ├── models.py       # Модель Credential (связующая)
│   │   │   ├── schemas.py
│   │   │   ├── router.py
│   │   │   └── templates/
│   │   │
│   │   ├── instructions/       # Модуль "Памятки"
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── router.py
│   │   │   └── templates/
│   │   │
│   │   ├── subscriptions/      # Модуль "Подписки"
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── router.py
│   │   │   └── templates/
│   │   │
│   │   └── auth/               # Модуль "Авторизация" (вход в систему)
│   │       ├── __init__.py
│   │       ├── models.py       # Модель User
│   │       ├── schemas.py
│   │       ├── router.py
│   │       └── templates/
│   │           └── login.html
│   │
│   ├── templates/              # Глобальные шаблоны (каркас сайта)
│   │   ├── base.html           # Базовый HTML (шапка, меню, подвал)
│   │   └── index.html          # Главная страница (поиск)
│   │
│   └── static/                 # Глобальная статика
│       ├── css/
│       └── js/
│
└── alembic/                    # Миграции БД (в корне, чтобы видеть всё)
    ├── versions/
    └── env.py
```
