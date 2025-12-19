# KitapAlem (Django + PostgreSQL)

## Быстрый старт
1) Создано БД `kitapalem` в pgAdmin (PostgreSQL).
2) Установила зависимости:
   - `python -m venv venv`
   - `pip install -r requirements.txt`

3) Настроила переменные окружения :
   - POSTGRES_DB=kitapalem
   - POSTGRES_USER=postgres
   - POSTGRES_PASSWORD=25893010
   - POSTGRES_HOST=127.0.0.1
   - POSTGRES_PORT=5432

4) Миграции и суперпользователь:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
   - `python manage.py createsuperuser`

5) Запустила сервер:
   - `python manage.py runserver`

## Что сделала в админке 
- Добавила несколько `Genre` рус и каз версии
- Добавила несколько `Book` 
- Затем создала объявления в /market/new

## Google OAuth (allauth)
- создала OAuth client в Google Cloud
- прописала Client ID/Secret в админке: Social Applications
