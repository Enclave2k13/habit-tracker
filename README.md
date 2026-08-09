# Habit Tracker

Бэкенд SPA-приложения для отслеживания полезных привычек по мотивам книги
Джеймса Клира «Атомные привычки».

## Стек

- Python 3.13, Django 6.0, Django REST Framework
- JWT-авторизация (`djangorestframework-simplejwt`)
- Celery + Redis (отложенные напоминания в Telegram)
- PostgreSQL (Docker), drf-spectacular (документация)
- pytest + pytest-cov (тесты, покрытие 96%+)

## Структура проекта

```
config/   — настройки проекта, URL-конфигурация, Celery
users/    — кастомная модель User (email), регистрация, профиль, JWT
habits/   — модель Habit, валидаторы, эндпоинты, права доступа
tg/       — интеграция с Telegram: отправка сообщений, Celery-задачи, бот
```

## Установка и запуск

1. Клонируйте репозиторий и создайте виртуальное окружение:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   ```

2. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

3. Поднимите PostgreSQL и Redis через Docker:

   ```bash
   docker compose up -d
   ```

   PostgreSQL доступен на порту `5433`, Redis — на `6379`.

4. Настройте окружение:

   ```bash
   copy .env.template .env
   ```

   Впишите в `.env` свой `SECRET_KEY` и токен Telegram-бота
   (`TELEGRAM_BOT_TOKEN`). Если на вашей машине порт `5433` занят — поправьте
   `POSTGRES_PORT` в `.env` и `ports` в `docker-compose.yml`.

5. Примените миграции и запустите сервер:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Запуск Celery и бота

Запустите в отдельных терминалах:

```bash
celery -A config worker -l info --pool=solo
celery -A config beat -l info
python manage.py tg_bot
```

Celery каждую минуту проверяет привычки, время которых совпадает с текущим,
и отправляет уведомление владельцу в Telegram.

## Привязка Telegram

1. Создайте бота у [@BotFather](https://t.me/BotFather) (команда `/newbot`),
   скопируйте токен в `TELEGRAM_BOT_TOKEN` в `.env`.
2. Запустите `python manage.py tg_bot` и напишите боту свой email — тот, что
   указан при регистрации. Бот сохранит ваш `chat_id`, и начнут приходить
   уведомления.
3. Для проверки создайте привычку со временем на пару минут вперёд.

## Эндпоинты

Документация (Swagger UI): `http://127.0.0.1:8000/api/docs/swagger/`
Redoc: `http://127.0.0.1:8000/api/docs/redoc/`
Схема: `http://127.0.0.1:8000/api/schema/`

Права доступа: каждый пользователь управляет только своими привычками (CRUD);
публичные привычки видны всем авторизованным пользователям без права на
редактирование. Пагинация — `limit`/`offset`, ответ вида
`{"count", "next", "previous", "results"}`.

## Правила валидации привычки

- Нельзя одновременно указать вознаграждение и связанную привычку.
- Время на выполнение — не более 120 секунд.
- Связанная привычка должна быть приятной и принадлежать текущему пользователю.
- У приятной привычки не может быть вознаграждения или связанной привычки.
- Периодичность — от 1 до 7 дней.

## Тесты

```bash
pytest
```

Покрытие тестами — 96%+ (порог 80% задан в `pytest.ini`).
