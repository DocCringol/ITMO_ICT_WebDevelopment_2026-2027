# ЛР3. Примеры запросов

Все запросы выполнены к запущенному серверу на демо-данных (`python manage.py loaddata demo`
даёт тот же набор). Тело запроса и ответ - JSON. Запросы к `/api/` идут с заголовком
`Authorization: Token <ключ>`: изменения - с токеном администратора, чтение - с токеном
обычного пользователя. Токен ниже взят для примера.

Пример того же запроса через curl:

```bash
curl -X POST http://127.0.0.1:8000/api/clubs/ \
     -H "Authorization: Token c7fa0ba803fb6fb2cc4e8d7703557f4639b8c6d0" \
     -H "Content-Type: application/json" \
     -d '{"name": "Альпклуб ИТМО", "country": "Россия", "city": "Санкт-Петербург",
          "contact_person": "Соколов Андрей", "email": "alpclub@itmo.example", "phone": "+7 812 000-00-01"}'
```

### POST `/auth/users/`
```json
{
  "username": "reader",
  "password": "Climb-pass-2026",
  "email": "reader@example.com"
}
```
**Ответ** 201:
```json
{
  "email": "reader@example.com",
  "username": "reader",
  "id": 2
}
```

### POST `/auth/token/login/`
```json
{
  "username": "reader",
  "password": "Climb-pass-2026"
}
```
**Ответ** 200:
```json
{
  "auth_token": "c7fa0ba803fb6fb2cc4e8d7703557f4639b8c6d0"
}
```

### GET `/auth/users/me/`
**Ответ** 200:
```json
{
  "email": "reader@example.com",
  "id": 2,
  "username": "reader"
}
```

### POST `/api/clubs/`
```json
{
  "name": "Альпклуб ИТМО",
  "country": "Россия",
  "city": "Санкт-Петербург",
  "contact_person": "Соколов Андрей",
  "email": "alpclub@itmo.example",
  "phone": "+7 812 000-00-01"
}
```
**Ответ** 201:
```json
{
  "id": 1,
  "name": "Альпклуб ИТМО",
  "country": "Россия",
  "city": "Санкт-Петербург",
  "contact_person": "Соколов Андрей",
  "email": "alpclub@itmo.example",
  "phone": "+7 812 000-00-01"
}
```

### POST `/api/climbers/`
```json
{
  "last_name": "Иванов",
  "first_name": "Пётр",
  "address": "Санкт-Петербург, ул. Гороховая, 12",
  "phone": "+7 911 100-00-01",
  "club": 1
}
```
**Ответ** 201:
```json
{
  "id": 1,
  "last_name": "Иванов",
  "first_name": "Пётр",
  "address": "Санкт-Петербург, ул. Гороховая, 12",
  "phone": "+7 911 100-00-01",
  "club": 1
}
```

### POST `/api/mountains/`
```json
{
  "name": "Эльбрус",
  "height": 5642,
  "country": "Россия",
  "region": "Кабардино-Балкария, Приэльбрусье"
}
```
**Ответ** 201:
```json
{
  "id": 1,
  "name": "Эльбрус",
  "height": 5642,
  "country": "Россия",
  "region": "Кабардино-Балкария, Приэльбрусье"
}
```

### POST `/api/routes/`
```json
{
  "mountain": 1,
  "name": "Классика с юга",
  "description": "От станции Гарабаши через приюты Бочки и седловину на Западную вершину.",
  "duration_days": 7
}
```
**Ответ** 201:
```json
{
  "id": 1,
  "name": "Классика с юга",
  "description": "От станции Гарабаши через приюты Бочки и седловину на Западную вершину.",
  "duration_days": 7,
  "mountain": 1
}
```

### POST `/api/ascents/`
```json
{
  "title": "Эльбрус, июль 2025",
  "route": 1,
  "planned_start": "2025-07-05T08:00",
  "planned_end": "2025-07-12T18:00",
  "climbers": [
    1,
    2,
    3,
    6
  ]
}
```
**Ответ** 201:
```json
{
  "id": 1,
  "climbers": [
    6,
    1,
    3,
    2
  ],
  "title": "Эльбрус, июль 2025",
  "planned_start": "2025-07-05 08:00",
  "planned_end": "2025-07-12 18:00",
  "actual_start": null,
  "actual_end": null,
  "is_successful": null,
  "report": "",
  "route": 1
}
```

### PATCH `/api/participants/5/`
```json
{
  "is_leader": true
}
```
**Ответ** 200:
```json
{
  "id": 5,
  "outcome": "pending",
  "incident": "",
  "is_leader": true,
  "ascent": 2,
  "climber": 1
}
```

### POST `/api/ascents/2/complete/`
```json
{
  "actual_start": "2025-08-10T07:30",
  "actual_end": "2025-08-16T18:00",
  "is_successful": true,
  "report": "На спуске Волкова подвернула ногу на леднике, группа спустила её до метеостанции, дальше эвакуация вертолётом.",
  "participants": [
    {
      "climber": 1,
      "outcome": "success",
      "incident": ""
    },
    {
      "climber": 4,
      "outcome": "success",
      "incident": ""
    },
    {
      "climber": 5,
      "outcome": "injury",
      "incident": "Подвернула ногу на леднике при спуске, эвакуирована вертолётом"
    }
  ]
}
```
**Ответ** 200:
```json
{
  "id": 2,
  "route": {
    "id": 3,
    "mountain": {
      "id": 2,
      "name": "Казбек",
      "height": 5033,
      "country": "Россия / Грузия",
      "region": "Центральный Кавказ"
    },
    "name": "Классика с грузинской стороны",
    "description": "Через Гергети, метеостанцию и плато.",
    "duration_days": 7
  },
  "participants": [
    {
      "id": 5,
      "climber": {
        "id": 1,
        "last_name": "Иванов",
        "first_name": "Пётр",
        "address": "Санкт-Петербург, ул. Гороховая, 12",
        "phone": "+7 911 100-00-01",
        "club": 1
      },
      "outcome": "success",
      "outcome_display": "Успешно",
      "incident": "",
      "is_leader": true
    },
    {
      "id": 6,
      "climber": {
        "id": 4,
        "last_name": "Орлов",
        "first_name": "Денис",
        "address": "Москва, ул. Арбат, 5",
        "phone": "+7 903 200-00-04",
        "club": 2
      },
      "outcome": "success",
      "outcome_display": "Успешно",
      "incident": "",
      "is_leader": false
    },
    {
      "id": 7,
      "climber": {
        "id": 5,
        "last_name": "Волкова",
        "first_name": "Мария",
        "address": "Москва, Ленинский пр., 30",
        "phone": "+7 909 200-00-05",
        "club": 2
      },
      "outcome": "injury",
      "outcome_display": "Травма",
      "incident": "Подвернула ногу на леднике при спуске, эвакуирована вертолётом",
      "is_leader": false
    }
  ],
  "title": "Казбек, август 2025",
  "planned_start": "2025-08-10 07:00",
  "planned_end": "2025-08-17 19:00",
  "actual_start": "2025-08-10 07:30",
  "actual_end": "2025-08-16 18:00",
  "is_successful": true,
  "report": "На спуске Волкова подвернула ногу на леднике, группа спустила её до метеостанции, дальше эвакуация вертолётом."
}
```

### GET `/api/clubs/1/`
**Ответ** 200:
```json
{
  "id": 1,
  "climbers": [
    {
      "id": 8,
      "last_name": "Белов",
      "first_name": "Игорь",
      "address": "Санкт-Петербург, ул. Типанова, 8",
      "phone": "+7 952 100-00-08",
      "club": 1
    },
    {
      "id": 1,
      "last_name": "Иванов",
      "first_name": "Пётр",
      "address": "Санкт-Петербург, ул. Гороховая, 12",
      "phone": "+7 911 100-00-01",
      "club": 1
    },
    {
      "id": 3,
      "last_name": "Кузнецов",
      "first_name": "Алексей",
      "address": "Санкт-Петербург, ул. Савушкина, 3",
      "phone": "+7 931 100-00-03",
      "club": 1
    },
    {
      "id": 2,
      "last_name": "Смирнова",
      "first_name": "Ольга",
      "address": "Санкт-Петербург, Московский пр., 100",
      "phone": "+7 921 100-00-02",
      "club": 1
    }
  ],
  "name": "Альпклуб ИТМО",
  "country": "Россия",
  "city": "Санкт-Петербург",
  "contact_person": "Соколов Андрей",
  "email": "alpclub@itmo.example",
  "phone": "+7 812 000-00-01"
}
```

### GET `/api/mountains/1/`
**Ответ** 200:
```json
{
  "id": 1,
  "routes": [
    {
      "id": 1,
      "name": "Классика с юга",
      "description": "От станции Гарабаши через приюты Бочки и седловину на Западную вершину.",
      "duration_days": 7,
      "mountain": 1
    },
    {
      "id": 2,
      "name": "С севера",
      "description": "От поляны Эммануэля через скалы Ленца на Восточную вершину.",
      "duration_days": 9,
      "mountain": 1
    }
  ],
  "name": "Эльбрус",
  "height": 5642,
  "country": "Россия",
  "region": "Кабардино-Балкария, Приэльбрусье"
}
```

### GET `/api/ascents/2/`
**Ответ** 200:
```json
{
  "id": 2,
  "route": {
    "id": 3,
    "mountain": {
      "id": 2,
      "name": "Казбек",
      "height": 5033,
      "country": "Россия / Грузия",
      "region": "Центральный Кавказ"
    },
    "name": "Классика с грузинской стороны",
    "description": "Через Гергети, метеостанцию и плато.",
    "duration_days": 7
  },
  "participants": [
    {
      "id": 5,
      "climber": {
        "id": 1,
        "last_name": "Иванов",
        "first_name": "Пётр",
        "address": "Санкт-Петербург, ул. Гороховая, 12",
        "phone": "+7 911 100-00-01",
        "club": 1
      },
      "outcome": "success",
      "outcome_display": "Успешно",
      "incident": "",
      "is_leader": true
    },
    {
      "id": 6,
      "climber": {
        "id": 4,
        "last_name": "Орлов",
        "first_name": "Денис",
        "address": "Москва, ул. Арбат, 5",
        "phone": "+7 903 200-00-04",
        "club": 2
      },
      "outcome": "success",
      "outcome_display": "Успешно",
      "incident": "",
      "is_leader": false
    },
    {
      "id": 7,
      "climber": {
        "id": 5,
        "last_name": "Волкова",
        "first_name": "Мария",
        "address": "Москва, Ленинский пр., 30",
        "phone": "+7 909 200-00-05",
        "club": 2
      },
      "outcome": "injury",
      "outcome_display": "Травма",
      "incident": "Подвернула ногу на леднике при спуске, эвакуирована вертолётом",
      "is_leader": false
    }
  ],
  "title": "Казбек, август 2025",
  "planned_start": "2025-08-10 07:00",
  "planned_end": "2025-08-17 19:00",
  "actual_start": "2025-08-10 07:30",
  "actual_end": "2025-08-16 18:00",
  "is_successful": true,
  "report": "На спуске Волкова подвернула ногу на леднике, группа спустила её до метеостанции, дальше эвакуация вертолётом."
}
```

### GET `/api/climbers/1/`
**Ответ** 200:
```json
{
  "id": 1,
  "club": {
    "id": 1,
    "name": "Альпклуб ИТМО",
    "country": "Россия",
    "city": "Санкт-Петербург",
    "contact_person": "Соколов Андрей",
    "email": "alpclub@itmo.example",
    "phone": "+7 812 000-00-01"
  },
  "ascents": [
    {
      "ascent": 1,
      "title": "Эльбрус, июль 2025",
      "mountain": "Эльбрус",
      "planned_start": "2025-07-05 08:00",
      "outcome": "Успешно"
    },
    {
      "ascent": 2,
      "title": "Казбек, август 2025",
      "mountain": "Казбек",
      "planned_start": "2025-08-10 07:00",
      "outcome": "Успешно"
    },
    {
      "ascent": 5,
      "title": "Белуха, 2027 (план)",
      "mountain": "Белуха",
      "planned_start": "2027-07-15 08:00",
      "outcome": "Восхождение не завершено"
    }
  ],
  "last_name": "Иванов",
  "first_name": "Пётр",
  "address": "Санкт-Петербург, ул. Гороховая, 12",
  "phone": "+7 911 100-00-01"
}
```

### PATCH `/api/climbers/8/`
```json
{
  "address": "Санкт-Петербург, ул. Типанова, 10"
}
```
**Ответ** 200:
```json
{
  "id": 8,
  "last_name": "Белов",
  "first_name": "Игорь",
  "address": "Санкт-Петербург, ул. Типанова, 10",
  "phone": "+7 952 100-00-08",
  "club": 1
}
```

### PUT `/api/mountains/5/`
```json
{
  "name": "Монблан",
  "height": 4806,
  "country": "Франция / Италия",
  "region": "Альпы, массив Монблан"
}
```
**Ответ** 200:
```json
{
  "id": 5,
  "name": "Монблан",
  "height": 4806,
  "country": "Франция / Италия",
  "region": "Альпы, массив Монблан"
}
```

### DELETE `/api/clubs/4/`
**Ответ** 204:
```json
null
```

### GET `/api/analytics/climbers-in-period/?from=2025-07-01&to=2025-07-31`
**Ответ** 200:
```json
[
  {
    "id": 6,
    "last_name": "Асанов",
    "first_name": "Бакыт",
    "address": "Бишкек, пр. Чуй, 120",
    "phone": "+996 700 300-00-06",
    "club": 3
  },
  {
    "id": 1,
    "last_name": "Иванов",
    "first_name": "Пётр",
    "address": "Санкт-Петербург, ул. Гороховая, 12",
    "phone": "+7 911 100-00-01",
    "club": 1
  },
  {
    "id": 3,
    "last_name": "Кузнецов",
    "first_name": "Алексей",
    "address": "Санкт-Петербург, ул. Савушкина, 3",
    "phone": "+7 931 100-00-03",
    "club": 1
  },
  {
    "id": 4,
    "last_name": "Орлов",
    "first_name": "Денис",
    "address": "Москва, ул. Арбат, 5",
    "phone": "+7 903 200-00-04",
    "club": 2
  },
  {
    "id": 2,
    "last_name": "Смирнова",
    "first_name": "Ольга",
    "address": "Санкт-Петербург, Московский пр., 100",
    "phone": "+7 921 100-00-02",
    "club": 1
  },
  {
    "id": 7,
    "last_name": "Токтогулов",
    "first_name": "Айбек",
    "address": "Бишкек, ул. Киевская, 44",
    "phone": "+996 770 300-00-07",
    "club": 3
  }
]
```

### GET `/api/analytics/ascents-in-period/?from=2025-08-01&to=2025-08-31`
**Ответ** 200:
```json
[
  {
    "id": 3,
    "route": {
      "id": 4,
      "mountain": {
        "id": 3,
        "name": "Пик Ленина",
        "height": 7134,
        "country": "Киргизия / Таджикистан",
        "region": "Памир, Заалайский хребет"
      },
      "name": "Через Раздельную",
      "description": "Классический маршрут от базового лагеря Ачик-Таш через лагеря I–III.",
      "duration_days": 21
    },
    "participants": [
      {
        "id": 8,
        "climber": {
          "id": 3,
          "last_name": "Кузнецов",
          "first_name": "Алексей",
          "address": "Санкт-Петербург, ул. Савушкина, 3",
          "phone": "+7 931 100-00-03",
          "club": 1
        },
        "outcome": "not_reached",
        "outcome_display": "Не дошёл до вершины",
        "incident": "Не дошёл до вершины: штурм отменён из-за непогоды",
        "is_leader": false
      },
      {
        "id": 9,
        "climber": {
          "id": 4,
          "last_name": "Орлов",
          "first_name": "Денис",
          "address": "Москва, ул. Арбат, 5",
          "phone": "+7 903 200-00-04",
          "club": 2
        },
        "outcome": "injury",
        "outcome_display": "Травма",
        "incident": "Отстал при спуске к лагерю III, найден спасателями через сутки, обморожение",
        "is_leader": false
      },
      {
        "id": 10,
        "climber": {
          "id": 6,
          "last_name": "Асанов",
          "first_name": "Бакыт",
          "address": "Бишкек, пр. Чуй, 120",
          "phone": "+996 700 300-00-06",
          "club": 3
        },
        "outcome": "not_reached",
        "outcome_display": "Не дошёл до вершины",
        "incident": "Не дошёл до вершины: штурм отменён из-за непогоды",
        "is_leader": true
      },
      {
        "id": 11,
        "climber": {
          "id": 7,
          "last_name": "Токтогулов",
          "first_name": "Айбек",
          "address": "Бишкек, ул. Киевская, 44",
          "phone": "+996 770 300-00-07",
          "club": 3
        },
        "outcome": "not_reached",
        "outcome_display": "Не дошёл до вершины",
        "incident": "Не дошёл до вершины: штурм отменён из-за непогоды",
        "is_leader": false
      }
    ],
    "title": "Пик Ленина, 2025",
    "planned_start": "2025-07-20 06:00",
    "planned_end": "2025-08-10 20:00",
    "actual_start": "2025-07-21 06:00",
    "actual_end": "2025-08-08 20:00",
    "is_successful": false,
    "report": "На высоте 6400 м группу накрыла непогода, штурм отменён. Орлов отстал при спуске к лагерю III, найден спасателями через сутки с обморожением."
  },
  {
    "id": 2,
    "route": {
      "id": 3,
      "mountain": {
        "id": 2,
        "name": "Казбек",
        "height": 5033,
        "country": "Россия / Грузия",
        "region": "Центральный Кавказ"
      },
      "name": "Классика с грузинской стороны",
      "description": "Через Гергети, метеостанцию и плато.",
      "duration_days": 7
    },
    "participants": [
      {
        "id": 5,
        "climber": {
          "id": 1,
          "last_name": "Иванов",
          "first_name": "Пётр",
          "address": "Санкт-Петербург, ул. Гороховая, 12",
          "phone": "+7 911 100-00-01",
          "club": 1
        },
        "outcome": "success",
        "outcome_display": "Успешно",
        "incident": "",
        "is_leader": true
      },
      {
        "id": 6,
        "climber": {
          "id": 4,
          "last_name": "Орлов",
          "first_name": "Денис",
          "address": "Москва, ул. Арбат, 5",
          "phone": "+7 903 200-00-04",
          "club": 2
        },
        "outcome": "success",
        "outcome_display": "Успешно",
        "incident": "",
        "is_leader": false
      },
      {
        "id": 7,
        "climber": {
          "id": 5,
          "last_name": "Волкова",
          "first_name": "Мария",
          "address": "Москва, Ленинский пр., 30",
          "phone": "+7 909 200-00-05",
          "club": 2
        },
        "outcome": "injury",
        "outcome_display": "Травма",
        "incident": "Подвернула ногу на леднике при спуске, эвакуирована вертолётом",
        "is_leader": false
      }
    ],
    "title": "Казбек, август 2025",
    "planned_start": "2025-08-10 07:00",
    "planned_end": "2025-08-17 19:00",
    "actual_start": "2025-08-10 07:30",
    "actual_end": "2025-08-16 18:00",
    "is_successful": true,
    "report": "На спуске Волкова подвернула ногу на леднике, группа спустила её до метеостанции, дальше эвакуация вертолётом."
  }
]
```

### GET `/api/analytics/climbers-per-mountain/`
**Ответ** 200:
```json
[
  {
    "id": 1,
    "mountain": "Эльбрус",
    "height": 5642,
    "climbers_count": 6
  },
  {
    "id": 2,
    "mountain": "Казбек",
    "height": 5033,
    "climbers_count": 2
  },
  {
    "id": 4,
    "mountain": "Белуха",
    "height": 4506,
    "climbers_count": 0
  },
  {
    "id": 5,
    "mountain": "Монблан",
    "height": 4806,
    "climbers_count": 0
  },
  {
    "id": 3,
    "mountain": "Пик Ленина",
    "height": 7134,
    "climbers_count": 0
  }
]
```

### GET `/api/analytics/mountains-without-ascents/`
**Ответ** 200:
```json
[
  {
    "id": 4,
    "name": "Белуха",
    "height": 4506,
    "country": "Россия / Казахстан",
    "region": "Алтай, Катунский хребет"
  },
  {
    "id": 5,
    "name": "Монблан",
    "height": 4806,
    "country": "Франция / Италия",
    "region": "Альпы, массив Монблан"
  }
]
```

### GET `/api/analytics/climber-mountain-ascents/`
**Ответ** 200:
```json
[
  {
    "climber_id": 6,
    "climber": "Асанов Бакыт",
    "mountain_id": 3,
    "mountain": "Пик Ленина",
    "ascents_count": 1
  },
  {
    "climber_id": 6,
    "climber": "Асанов Бакыт",
    "mountain_id": 1,
    "mountain": "Эльбрус",
    "ascents_count": 1
  },
  {
    "climber_id": 8,
    "climber": "Белов Игорь",
    "mountain_id": 1,
    "mountain": "Эльбрус",
    "ascents_count": 1
  },
  {
    "climber_id": 5,
    "climber": "Волкова Мария",
    "mountain_id": 2,
    "mountain": "Казбек",
    "ascents_count": 1
  },
  {
    "climber_id": 5,
    "climber": "Волкова Мария",
    "mountain_id": 1,
    "mountain": "Эльбрус",
    "ascents_count": 1
  },
  {
    "climber_id": 1,
    "climber": "Иванов Пётр",
    "mountain_id": 2,
    "mountain": "Казбек",
    "ascents_count": 1
  },
  {
    "climber_id": 1,
    "climber": "Иванов Пётр",
    "mountain_id": 1,
    "mountain": "Эльбрус",
    "ascents_count": 1
  },
  {
    "climber_id": 3,
    "climber": "Кузнецов Алексей",
    "mountain_id": 3,
    "mountain": "Пик Ленина",
    "ascents_count": 1
  },
  {
    "climber_id": 3,
    "climber": "Кузнецов Алексей",
    "mountain_id": 1,
    "mountain": "Эльбрус",
    "ascents_count": 1
  },
  {
    "climber_id": 4,
    "climber": "Орлов Денис",
    "mountain_id": 2,
    "mountain": "Казбек",
    "ascents_count": 1
  },
  {
    "climber_id": 4,
    "climber": "Орлов Денис",
    "mountain_id": 3,
    "mountain": "Пик Ленина",
    "ascents_count": 1
  },
  {
    "climber_id": 2,
    "climber": "Смирнова Ольга",
    "mountain_id": 1,
    "mountain": "Эльбрус",
    "ascents_count": 2
  },
  {
    "climber_id": 7,
    "climber": "Токтогулов Айбек",
    "mountain_id": 3,
    "mountain": "Пик Ленина",
    "ascents_count": 1
  }
]
```

### GET `/api/reports/mountains/?from=2025-01-01&to=2026-12-31`
**Ответ** 200:
```json
{
  "from": "2025-01-01",
  "to": "2026-12-31",
  "mountains": [
    {
      "mountain": "Казбек",
      "height": 5033,
      "ascents": [
        {
          "id": 2,
          "title": "Казбек, август 2025",
          "route": "Классика с грузинской стороны",
          "actual_start": "2025-08-10 07:30",
          "actual_end": "2025-08-16 18:00",
          "is_successful": true,
          "members_count": 3
        }
      ]
    },
    {
      "mountain": "Пик Ленина",
      "height": 7134,
      "ascents": [
        {
          "id": 3,
          "title": "Пик Ленина, 2025",
          "route": "Через Раздельную",
          "actual_start": "2025-07-21 06:00",
          "actual_end": "2025-08-08 20:00",
          "is_successful": false,
          "members_count": 4
        }
      ]
    },
    {
      "mountain": "Эльбрус",
      "height": 5642,
      "ascents": [
        {
          "id": 1,
          "title": "Эльбрус, июль 2025",
          "route": "Классика с юга",
          "actual_start": "2025-07-05 09:00",
          "actual_end": "2025-07-12 16:00",
          "is_successful": true,
          "members_count": 4
        },
        {
          "id": 4,
          "title": "Эльбрус с севера, 2026",
          "route": "С севера",
          "actual_start": "2026-06-01 07:15",
          "actual_end": "2026-06-09 17:00",
          "is_successful": true,
          "members_count": 3
        }
      ]
    }
  ],
  "total_participants": 14
}
```
