# Лабораторная работа 3. Альпинистский клуб (вариант 15)

REST API на Django 5.2 + Django REST Framework + Djoser, СУБД PostgreSQL.
Документация эндпоинтов: `docs/lab3/report.md` в корне репозитория.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# PostgreSQL в контейнере: база climbing, postgres:postgres, порт 5432
docker compose up -d          # или: podman compose up -d
# Свою базу можно указать переменными DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

python manage.py migrate
python manage.py loaddata demo        # клубы, альпинисты, горы, маршруты, восхождения
python manage.py createsuperuser      # администратор клуба (is_staff) - может изменять данные
python manage.py runserver
```

Токен: `POST /auth/token/login/` с `username` и `password`, дальше заголовок `Authorization: Token <ключ>`.
