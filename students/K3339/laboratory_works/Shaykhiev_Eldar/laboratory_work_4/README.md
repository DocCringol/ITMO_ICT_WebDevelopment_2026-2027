# Лабораторная работа 4. Альпинистский клуб

Клиент на Vue 3, Vue Router, Axios и Vuetify. Сервер используется из соседнего каталога `laboratory_work_3`, база данных PostgreSQL.

## Запуск сервера

Сервер запускается из `laboratory_work_3/` с активным Python-окружением.

```bash
python -m pip install -r requirements.txt
docker compose up -d
python manage.py migrate
python manage.py loaddata demo
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Вместо Docker можно использовать `podman compose up -d`. `createsuperuser` создаёт администратора клуба. Обычный участник регистрируется через интерфейс. У одного пользователя может быть один токен Djoser. Выход и смена пароля аннулируют его на сервере.

## Запуск клиента

Клиент запускается из `laboratory_work_4/`. Подойдёт Node.js 22.12+ или 24.

```bash
npm ci
npm run dev
```

Основной интерфейс открывается на <http://localhost:5173/>. Практика 4.2 доступна на <http://localhost:5173/practice.html#/hi>. Для просмотра списка в практике сначала войдите в клуб в той же вкладке. Добавление вершины доступно администратору.

Клиент обращается к `http://127.0.0.1:8000`. Другой URL задаётся переменной `VITE_API_URL` при старте Vite или сборке. Django принимает origin `localhost` и `127.0.0.1` на портах 5173 и 4173. Если клиент работает на другом адресе, задайте полный перечень разрешённых origin в `CORS_ALLOWED_ORIGINS` через запятую и перезапустите Django.

```bash
npm run build
npm run preview
```

Готовая сборка находится в `dist/`. В `docs/lab4/report.md` описаны интерфейсы, запросы и настройка CORS.
