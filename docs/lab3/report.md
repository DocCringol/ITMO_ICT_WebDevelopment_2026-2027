# Лабораторная работа 3. REST API на Django REST Framework

Выполнил: Шайхиев Эльдар Ильхамович, группа K3339.

**Цель работы:** овладеть практическими навыками реализации REST API средствами Django REST
Framework.

**Вариант 15 - альпинистский клуб** (номер в журнале 35, вариантов двадцать: 35 → 15).

> Альпинистский клуб организует восхождения в разных точках мира. Для каждого восхождения
> формируется группа, в которую могут входить альпинисты из других клубов. Хранится информация о
> клубах, маршруте и продолжительности восхождения, плановых и фактических датах начала и
> завершения, участниках, горе (название, высота, страна, район). После завершения фиксируется
> успешность для каждого участника и группы в целом, а при нештатных ситуациях - что случилось с
> каждым участником и пояснение о группе.
>
> Администратор добавляет и изменяет сведения об альпинистах и вершинах, формирует группы и
> вносит информацию после завершения восхождения.

Стек: Python 3.13, Django 5.2, Django REST Framework 3.18, Djoser 2.2, PostgreSQL 16. Код лежит в
`students/K3339/laboratory_works/Shaykhiev_Eldar/laboratory_work_3/`:

```text
laboratory_work_3/
  climbing_project/   настройки (DRF, Djoser, PostgreSQL), корневой urls.py
  climbing/           models, serializers, views, permissions, admin, urls, fixtures/demo.json
  docker-compose.yml     PostgreSQL в контейнере
  requirements.txt, README.md
```

Примеры всех запросов с телами и ответами - на странице [Примеры запросов](examples.md).

## Модель данных

![ER-диаграмма базы данных](img/er.png)

| Модель | Поля | Связи |
|---|---|---|
| `Club` | название, страна, город, контактное лицо, e-mail, телефон | - |
| `Climber` | фамилия, имя, адрес, телефон | FK на `Club` (`PROTECT`) |
| `Mountain` | название, высота, страна, район | - |
| `Route` | название, описание маршрута, продолжительность в днях | FK на `Mountain` |
| `Ascent` | название группы, плановые и фактические начало и завершение, успех группы, пояснение о группе | FK на `Route` (`PROTECT`), М:М с `Climber` через `AscentParticipant` |
| `AscentParticipant` | итог для участника, что случилось, руководитель группы | FK на `Ascent` и `Climber`, пара уникальна |

Решения, которые стоит пояснить:

- **Восхождение = группа.** Вариант говорит «для каждого восхождения формируется группа», поэтому
  отдельной модели группы нет: состав группы - это участники восхождения.
- **Состав группы - связь М:М с ассоциативной моделью `AscentParticipant`.** У связи есть свои
  атрибуты - итог для каждого участника, описание нештатной ситуации и отметка руководителя,
  поэтому промежуточная модель задана явно через `through`, как в практике 2.2.
- **Руководитель группы - флаг `is_leader` у участника.** Руководитель сам входит в группу, поэтому
  отдельная модель или связь с `Ascent` не нужны: достаточно отметить одну строку `AscentParticipant`.
- **Телефон у альпиниста.** Группа собирается из альпинистов разных клубов, и связываться с
  участником через его клуб неудобно. Телефон хранится там же, где ФИО и адрес, - в `Climber`.
- **Итог участника** - `choices`: восхождение не завершено, успешно, не дошёл до вершины, травма,
  пропал без вести, летальный исход. Успех группы - `BooleanField(null=True)`: `null` значит, что
  восхождение ещё не завершено.
- **Маршрут - отдельная модель.** «Описание маршрута и продолжительность» относятся к маршруту на
  гору, а не к конкретному восхождению: по одному маршруту ходят разные группы.
- **Альпинисты из других клубов** - у каждого альпиниста свой клуб, наш клуб - одна из записей
  `Club`.
- **`PROTECT`** на клубе и маршруте: нельзя удалить клуб, в котором есть альпинисты, и маршрут,
  по которому были восхождения, иначе пропадёт хроника. API отвечает на такую попытку 400.

```python title="climbing/models.py (фрагмент)"
class Ascent(models.Model):
    # Восхождение одной группы по маршруту; состав группы - через AscentParticipant
    title = models.CharField('Название группы', max_length=200)
    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name='ascents', verbose_name='Маршрут')
    planned_start = models.DateTimeField('Плановое начало')
    planned_end = models.DateTimeField('Плановое завершение')
    actual_start = models.DateTimeField('Фактическое начало', null=True, blank=True)
    actual_end = models.DateTimeField('Фактическое завершение', null=True, blank=True)
    # null - восхождение ещё не завершено
    is_successful = models.BooleanField('Успешно для группы', null=True, blank=True)
    report = models.TextField('Пояснение о группе', blank=True)
    climbers = models.ManyToManyField(Climber, through='AscentParticipant', related_name='ascents',
                                      verbose_name='Участники')
```

??? info "Полный листинг models.py"
    ```python
    --8<-- "students/K3339/laboratory_works/Shaykhiev_Eldar/laboratory_work_3/climbing/models.py"
    ```

## Регистрация, токены и права (Djoser)

Djoser даёт готовые эндпоинты регистрации, получения токена и данных о текущем пользователе.
Подключение - приложения `rest_framework.authtoken` и `djoser` в `INSTALLED_APPS` и два `include`:

```python title="climbing_project/urls.py"
urlpatterns = [
    path('admin/', admin.site.urls),
    # Djoser: регистрация /auth/users/, текущий пользователь /auth/users/me/, токен /auth/token/login/
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.authtoken')),
    path('api/', include('climbing.urls')),
]
```

По варианту система предназначена для администратора клуба, поэтому права такие: читать данные
может любой пользователь с токеном, а изменять - только администратор (`is_staff`). Это одно
правило на весь API, оно задано в настройках:

```python title="climbing/permissions.py"
class IsStaffOrReadOnly(BasePermission):
    """Читать может любой вошедший пользователь, изменять - только администратор клуба."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.method in SAFE_METHODS or request.user.is_staff
```

```python title="climbing_project/settings.py"
REST_FRAMEWORK = {
    # Djoser выдаёт токен, DRF проверяет его в заголовке Authorization: Token <ключ>
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'climbing.permissions.IsStaffOrReadOnly',
    ],
    'DATETIME_FORMAT': '%Y-%m-%d %H:%M',
}
```

Без токена API отвечает 401, обычный пользователь на POST/PUT/PATCH/DELETE получает 403.

## Эндпоинты

### Пользователи (Djoser)

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| POST | `/auth/users/` | `username`, `password`, `email` | 201, `{id, username, email}` |
| POST | `/auth/token/login/` | `username`, `password` | 200, `{auth_token}` |
| POST | `/auth/token/logout/` | заголовок с токеном | 204, токен удалён |
| GET | `/auth/users/me/` | заголовок с токеном | 200, `{id, username, email}` |

### CRUD

Для каждой сущности два адреса: список с созданием и один объект с чтением, изменением и
удалением. У одного объекта GET отдаёт вложенные связанные объекты, а PUT/PATCH принимают
связи как `id`.

| Метод | URL | Параметры (тело) | Ответ |
|---|---|---|---|
| GET | `/api/clubs/` | - | 200, список клубов |
| POST | `/api/clubs/` | `name`, `country`, `city`, `contact_person`, `email`, `phone` | 201, клуб |
| GET | `/api/clubs/<id>/` | - | 200, клуб + вложенный список `climbers` (**1:М**) |
| PUT, PATCH | `/api/clubs/<id>/` | поля клуба | 200, клуб |
| DELETE | `/api/clubs/<id>/` | - | 204; 400, если в клубе есть альпинисты |
| GET | `/api/climbers/` | - | 200, список альпинистов |
| POST | `/api/climbers/` | `last_name`, `first_name`, `address`, `phone`, `club` (id) | 201, альпинист |
| GET | `/api/climbers/<id>/` | - | 200, альпинист + вложенный `club` + список его восхождений с итогом |
| PUT, PATCH, DELETE | `/api/climbers/<id>/` | поля альпиниста | 200 / 204 |
| GET | `/api/mountains/` | - | 200, список гор |
| POST | `/api/mountains/` | `name`, `height`, `country`, `region` | 201, гора |
| GET | `/api/mountains/<id>/` | - | 200, гора + вложенный список `routes` (**1:М**) |
| PUT, PATCH, DELETE | `/api/mountains/<id>/` | поля горы | 200 / 204 |
| GET | `/api/routes/` | - | 200, список маршрутов |
| POST | `/api/routes/` | `mountain` (id), `name`, `description`, `duration_days` | 201, маршрут |
| GET | `/api/routes/<id>/` | - | 200, маршрут + вложенная `mountain` |
| PUT, PATCH, DELETE | `/api/routes/<id>/` | поля маршрута | 200 / 204; 400, если по маршруту были восхождения |
| GET | `/api/ascents/` | - | 200, список восхождений, `climbers` - список id |
| POST | `/api/ascents/` | `title`, `route` (id), `planned_start`, `planned_end`, `climbers` (список id) | 201, восхождение - **формирование группы** |
| GET | `/api/ascents/<id>/` | - | 200, восхождение + вложенные `route` → `mountain` и `participants` → `climber` (**М:М**) |
| PUT, PATCH | `/api/ascents/<id>/` | поля восхождения, `climbers` | 200; 400, если завершение раньше начала |
| DELETE | `/api/ascents/<id>/` | - | 204 |
| POST | `/api/ascents/<id>/complete/` | `actual_start`, `actual_end`, `is_successful`, `report`, `participants: [{climber, outcome, incident}]` | 200, восхождение с участниками - **итоги после завершения**; 400, если итог указан не для всех участников |
| GET, POST | `/api/participants/` | `ascent`, `climber`, `outcome`, `incident`, `is_leader` | список / 201 - добавить человека в группу |
| GET, PUT, PATCH, DELETE | `/api/participants/<id>/` | те же; PATCH с `is_leader` | 200 / 204; PATCH - назначить руководителя группы |

### Аналитика и отчёт

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/analytics/climbers-in-period/` | `from`, `to` (ГГГГ-ММ-ДД) | альпинисты, совершавшие восхождения в интервал дат |
| GET | `/api/analytics/ascents-in-period/` | `from`, `to` | восхождения (группы) за период, с участниками, по дате начала |
| GET | `/api/analytics/climbers-per-mountain/` | - | `[{mountain, height, climbers_count}]` - сколько альпинистов побывало на каждой горе |
| GET | `/api/analytics/mountains-without-ascents/` | - | вершины, на которые не было восхождений |
| GET | `/api/analytics/climber-mountain-ascents/` | - | `[{climber, mountain, ascents_count}]` - число восхождений каждого альпиниста на каждую гору |
| GET | `/api/reports/mountains/` | `from`, `to` | отчёт: по каждой горе группы за период в хронологическом порядке с числом участников, `total_participants` - итог по всему отчёту |

Без `from` или `to`, при неверной дате или если конец раньше начала - 400 с пояснением.

## Ключевой код

### Вложенные объекты

Для одного объекта GET отдаёт связанные объекты целиком, а не `id`. Например, восхождение
показывает маршрут вместе с горой и участников вместе с данными альпинистов. Участники
выводятся через ассоциативную модель, потому что нужны и альпинист, и его итог, и отметка
руководителя группы:

```python title="climbing/serializers.py (фрагмент)"
class ParticipantNestedSerializer(serializers.ModelSerializer):
    climber = ClimberSerializer(read_only=True)
    outcome_display = serializers.CharField(source='get_outcome_display', read_only=True)

    class Meta:
        model = AscentParticipant
        fields = ['id', 'climber', 'outcome', 'outcome_display', 'incident', 'is_leader']


class AscentDetailSerializer(serializers.ModelSerializer):
    # М:М - восхождение с вложенными участниками (через ассоциативную модель) и маршрутом
    route = RouteDetailSerializer(read_only=True)
    participants = ParticipantNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Ascent
        exclude = ['climbers']
```

Для связи 1:М - клуб со списком альпинистов (`related_name='climbers'`):

```python title="climbing/serializers.py (фрагмент)"
class ClubDetailSerializer(serializers.ModelSerializer):
    # 1:М - клуб и вложенный список его альпинистов
    climbers = ClimberSerializer(many=True, read_only=True)

    class Meta:
        model = Club
        fields = '__all__'
```

Выбор сериализатора по методу вынесен в миксин: GET получает вложенный, запись - плоский.
`select_related` и `prefetch_related` в queryset загружают связанные объекты заранее, иначе на
каждого участника уходил бы отдельный запрос:

```python title="climbing/views.py (фрагмент)"
class DetailSerializerMixin:
    # GET одного объекта отдаёт вложенные связи, PUT/PATCH принимают плоские id
    detail_serializer_class = None

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return self.detail_serializer_class
        return self.serializer_class
    ...


class AscentDetailView(DetailSerializerMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Ascent.objects.select_related('route__mountain').prefetch_related('participants__climber')
    serializer_class = AscentSerializer
    detail_serializer_class = AscentDetailSerializer
```

### Формирование группы

DRF не умеет записывать связь М:М, у которой задан `through`: такое поле `ModelSerializer`
делает только для чтения. Поэтому список участников объявлен явно как
`PrimaryKeyRelatedField(many=True)`, а в `create`/`update` сохраняется через
`ascent.climbers.set(...)`. Строки `AscentParticipant` при этом создаются с итогом по умолчанию
«восхождение не завершено». Руководителя группы отмечают там же, где состав: `PATCH
/api/participants/<id>/` с `"is_leader": true` ставит флаг у одного из участников.

```python title="climbing/serializers.py (фрагмент)"
class AscentSerializer(serializers.ModelSerializer):
    # Связь М:М идёт через AscentParticipant, поэтому DRF сам её не пишет -
    # состав группы передаётся списком id и сохраняется вручную
    climbers = serializers.PrimaryKeyRelatedField(many=True, queryset=Climber.objects.all(), required=False,
                                                  label='Участники')
    ...

    def create(self, validated_data):
        climbers = validated_data.pop('climbers', [])
        with transaction.atomic():
            ascent = Ascent.objects.create(**validated_data)
            ascent.climbers.set(climbers)
        return ascent
```

### Итоги после завершения восхождения

Отдельный эндпоинт принимает одним запросом всё, что вносится после восхождения: фактические
даты, успех группы, пояснение и итог каждого участника. Сериализатор проверяет, что итог указан
для каждого члена группы ровно один раз, и сохраняет всё в одной транзакции.

```python title="climbing/serializers.py (фрагмент)"
class AscentCompleteSerializer(serializers.Serializer):
    # Всё, что вносится после завершения восхождения: факт, итог группы и каждого участника
    actual_start = serializers.DateTimeField()
    actual_end = serializers.DateTimeField()
    is_successful = serializers.BooleanField()
    report = serializers.CharField(required=False, allow_blank=True, default='')
    participants = ParticipantResultSerializer(many=True)

    def validate(self, data):
        if data['actual_end'] < data['actual_start']:
            raise serializers.ValidationError('Фактическое завершение раньше фактического начала')
        group = set(self.instance.climbers.values_list('id', flat=True))
        sent = [p['climber'].id for p in data['participants']]
        if set(sent) != group or len(sent) != len(group):
            raise serializers.ValidationError('Нужно указать итог для каждого участника группы ровно один раз')
        return data
```

### Аналитические запросы

Восхождение попадает в период, если его фактические даты пересекаются с периодом. Плановые, но
не начавшиеся восхождения в аналитику не попадают.

```python title="climbing/views.py (фрагмент)"
def ascents_in_period(start, end):
    # Восхождение попадает в период, если его фактические даты пересекаются с периодом
    return Ascent.objects.filter(actual_start__date__lte=end, actual_end__date__gte=start)
```

1. **Альпинисты за интервал дат** - альпинисты, входящие в такие восхождения;
   `distinct()` убирает повторы тех, кто ходил несколько раз:
   `Climber.objects.filter(ascents__in=ascents_in_period(start, end)).distinct()`.
2. **Восхождения за период** - тот же queryset, отсортированный по `actual_start`.
3. **Сколько альпинистов побывало на каждой горе** - `annotate` с `Count(..., distinct=True)` по
   цепочке гора → маршруты → восхождения → участники. «Побывал» - значит дошёл до вершины,
   поэтому в подсчёт попадают только участники с итогом «успешно». Горы без восхождений тоже
   попадают в ответ с нулём:

    ```python
    Mountain.objects.annotate(
        climbers_count=Count(
            'routes__ascents__participants__climber', distinct=True,
            filter=Q(routes__ascents__participants__outcome='success'),
        )
    )
    ```

4. **Вершины без восхождений** - горы, у которых число начавшихся восхождений равно нулю:

    ```python
    Mountain.objects.annotate(
        ascents_count=Count('routes__ascents', filter=Q(routes__ascents__actual_start__isnull=False))
    ).filter(ascents_count=0)
    ```

5. **Восхождения каждого альпиниста на каждую гору** - группировка через `values()` по паре
   «альпинист, гора» и `annotate(Count)`; в SQL это `GROUP BY climber, mountain`:

    ```python
    AscentParticipant.objects.filter(ascent__actual_start__isnull=False)
        .values('climber_id', 'climber__last_name', 'climber__first_name',
                'ascent__route__mountain_id', 'ascent__route__mountain__name')
        .annotate(ascents_count=Count('ascent', distinct=True))
    ```

**Отчёт по горам за период.** Для каждой горы - группы, восходившие в период, в хронологическом
порядке, с числом участников в группе. В конце - итог по участникам за весь отчёт. Восхождения
периода отбираются один раз, число участников считается через `annotate`, а `Prefetch` раскладывает
восхождения по маршрутам гор:

```python title="climbing/views.py (фрагмент)"
ascents = (ascents_in_period(start, end).select_related('route')
           .annotate(members_count=Count('participants')).order_by('actual_start'))
mountains = Mountain.objects.filter(routes__ascents__in=ascents).distinct().prefetch_related(
    Prefetch('routes__ascents', queryset=ascents, to_attr='period_ascents'))
```

??? info "Полный листинг views.py"
    ```python
    --8<-- "students/K3339/laboratory_works/Shaykhiev_Eldar/laboratory_work_3/climbing/views.py"
    ```

??? info "Полный листинг serializers.py"
    ```python
    --8<-- "students/K3339/laboratory_works/Shaykhiev_Eldar/laboratory_work_3/climbing/serializers.py"
    ```

## Примеры работы

Восхождение с вложенными маршрутом, горой и участниками в browsable API DRF:

![Восхождение](img/api_ascent_detail.png)

Отчёт по горам за 2025–2026 годы: на Эльбрусе две группы, итог - 14 участников.

![Отчёт](img/api_report.png)

Восхождение с участниками в Django-admin (участники выводятся inline):

![Восхождение в админке](img/admin_ascent.png)

Все запросы с телами и ответами - на странице [Примеры запросов](examples.md).

## Проверка

Сценарий прогнан на PostgreSQL 16: все данные создавались через API, ответы сверены с ручным
подсчётом.

- Djoser: регистрация 201, токен, `/auth/users/me/` возвращает текущего пользователя.
- Без токена 401; обычный пользователь на POST получает 403.
- Созданы 3 клуба, 8 альпинистов, 5 гор, 5 маршрутов, 5 групп; у четырёх внесены итоги.
- Альпинист без телефона - 400.
- Руководитель: `PATCH /api/participants/5/` ставит `is_leader`, в `GET /api/ascents/2/` флаг
  ровно у одного участника (Иванов); в демо-данных в каждой из пяти групп один руководитель.
- Плановое завершение раньше начала - 400; итоги не для всех участников группы - 400.
- Вложенные GET: клуб с 4 альпинистами, гора с 2 маршрутами, восхождение с 3 участниками и
  горой «Казбек», альпинист с 3 восхождениями по датам.
- PATCH альпиниста, PUT горы, DELETE пустого клуба - 204; удалить клуб с альпинистами нельзя - 400.
- Альпинисты за июль 2025 - 6 (группы на Эльбрус и пик Ленина пересекаются с июлем).
- Восхождения за август 2025 - пик Ленина (начался в июле, закончился 8 августа) и Казбек.
- Побывали на горе: Эльбрус 6, Казбек 2 (у Волковой травма), пик Ленина 0 (штурм отменён).
- Без восхождений: Белуха (группа только запланирована) и Монблан.
- Смирнова дважды на Эльбрусе - разными маршрутами, но гора одна.
- Отчёт за 2025–2026: Казбек 3, пик Ленина 4, Эльбрус 4 + 3, итого 14.

## Запуск

```bash
pip install -r requirements.txt
docker compose up -d    # PostgreSQL в контейнере (docker-compose.yml)
python manage.py migrate
python manage.py loaddata demo
python manage.py createsuperuser
python manage.py runserver
```

## Вывод

Реализована серверная часть системы альпинистского клуба на Django REST Framework и PostgreSQL.
Модель данных хранит клубы, альпинистов, горы, маршруты и восхождения; состав группы - связь
«многие ко многим» через ассоциативную модель с итогом для каждого участника и отметкой
руководителя группы. API покрывает CRUD
по всем сущностям, отдаёт вложенные объекты для связей 1:М и М:М, принимает итоги восхождения
одним запросом и реализует все пять аналитических запросов варианта и отчёт по горам.
Регистрация и авторизация по токенам сделаны через Djoser, изменять данные может только
администратор.
