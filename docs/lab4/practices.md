# Практики 4.2 и 4.3

## 4.2. Работа с Vue.js

Для практики сделан отдельный вход `practice.html`. Маршрут `/hi` в Vue Router открывает первый компонент, а `/mountains` открывает представление со списком вершин и формой. После входа в клуб в той же вкладке нужно открыть `http://localhost:5173/practice.html#/hi`.

Представление запрашивает список с `GET /api/mountains/` через Axios и передаёт массив как prop в `MountainList`. Список отображает по одному элементу на вершину через `v-for`. `MountainForm` хранит значения в реактивном объекте через `v-model`. По `@submit.prevent` форма отправляет `POST /api/mountains/`. После успешного ответа форма посылает событие `created`, и родитель добавляет полученную вершину в список.

В практике используется локальный API варианта «Альпинистский клуб». Для проверки GET достаточно обычной учётной записи, для POST нужен администратор.

![Список и форма практики 4.2](img/practice.png)

## 4.3. Настройка CORS

У клиента `http://localhost:5173` и API `http://127.0.0.1:8000` разные origin. Браузер проверяет разрешение перед запросами с `Authorization` или JSON. Для этого он отправляет `OPTIONS` с запрашиваемым методом и заголовками.

Пакет `django-cors-headers` подключён в `INSTALLED_APPS`. `CorsMiddleware` стоит перед `CommonMiddleware`. В `CORS_ALLOWED_ORIGINS` указаны `localhost` и `127.0.0.1` на портах 5173 и 4173. Параметр `CORS_URLS_REGEX` ограничивает заголовки путями `/api/` и `/auth/`.

```bash
curl -i -X OPTIONS http://127.0.0.1:8000/api/ascents/ \
  -H 'Origin: http://localhost:5173' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: authorization, content-type'
```

В ответе есть `Access-Control-Allow-Origin: http://localhost:5173`, заголовок разрешённых методов содержит `POST`, а заголовок разрешённых заголовков содержит `authorization` и `content-type`. Для origin вне списка сервер не возвращает `Access-Control-Allow-Origin`. После preflight сервер по-прежнему проверяет токен и права для основного запроса.
