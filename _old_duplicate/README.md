# KitapAlem (Django + PostgreSQL)

## Быстрый старт
1) Создай БД `kitapalem` в pgAdmin (PostgreSQL).
2) Установи зависимости:
   - `python -m venv venv`
   - Windows: `venv\Scripts\activate` / macOS/Linux: `source venv/bin/activate`
   - `pip install -r requirements.txt`

3) Настрой переменные окружения (или оставь дефолт):
   - POSTGRES_DB=kitapalem
   - POSTGRES_USER=postgres
   - POSTGRES_PASSWORD=postgres
   - POSTGRES_HOST=127.0.0.1
   - POSTGRES_PORT=5432

4) Миграции и суперпользователь:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
   - `python manage.py createsuperuser`

5) Запусти сервер:
   - `python manage.py runserver`

## Что сделать в админке (обязательно для MVP)
- Добавь несколько `Genre`
- Добавь несколько `Book` (можно загрузить обложку)
- Затем создай объявления в /market/new

## John Henderson (бот)
Если хочешь, чтобы он автоматически добавлялся в новые сообщества:
- создай пользователя в админке с username: `john_henderson`

## Google OAuth (allauth)
В дев-режиме страницы уже есть, но для реального входа:
- создай OAuth client в Google Cloud
- пропиши Client ID/Secret в админке: Social Applications
