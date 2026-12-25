from django.db import models


class Club(models.Model):
    name = models.CharField('Название', max_length=200)
    country = models.CharField('Страна', max_length=100)
    city = models.CharField('Город', max_length=100)
    contact_person = models.CharField('Контактное лицо', max_length=200)
    email = models.EmailField('E-mail')
    phone = models.CharField('Телефон', max_length=30)

    class Meta:
        verbose_name = 'Клуб'
        verbose_name_plural = 'Клубы'
        ordering = ['name']

    def __str__(self):
        return self.name


class Climber(models.Model):
    last_name = models.CharField('Фамилия', max_length=100)
    first_name = models.CharField('Имя', max_length=100)
    address = models.CharField('Адрес', max_length=300)
    phone = models.CharField('Телефон', max_length=30)
    club = models.ForeignKey(Club, on_delete=models.PROTECT, related_name='climbers', verbose_name='Клуб')

    class Meta:
        verbose_name = 'Альпинист'
        verbose_name_plural = 'Альпинисты'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class Mountain(models.Model):
    name = models.CharField('Название', max_length=100)
    height = models.PositiveIntegerField('Высота, м')
    country = models.CharField('Страна', max_length=100)
    region = models.CharField('Район', max_length=200)

    class Meta:
        verbose_name = 'Гора'
        verbose_name_plural = 'Горы'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.height} м)'


class Route(models.Model):
    mountain = models.ForeignKey(Mountain, on_delete=models.CASCADE, related_name='routes', verbose_name='Гора')
    name = models.CharField('Название', max_length=200)
    description = models.TextField('Описание маршрута')
    duration_days = models.PositiveSmallIntegerField('Продолжительность, дней')

    class Meta:
        verbose_name = 'Маршрут'
        verbose_name_plural = 'Маршруты'
        ordering = ['mountain__name', 'name']

    def __str__(self):
        return f'{self.mountain.name}: {self.name}'


class Section(models.Model):
    name = models.CharField('Название отделения', max_length=200)
    climbers = models.ManyToManyField(Climber, related_name='sections', verbose_name='Состав')
    leader = models.ForeignKey(Climber, on_delete=models.PROTECT, null=True, blank=True,
                               related_name='led_sections', verbose_name='Руководитель')

    class Meta:
        verbose_name = 'Отделение'
        verbose_name_plural = 'Отделения'
        ordering = ['name', 'pk']

    def __str__(self):
        return self.name


class Ascent(models.Model):
    title = models.CharField('Название восхождения', max_length=200)
    section = models.ForeignKey(Section, on_delete=models.PROTECT, related_name='ascents',
                                verbose_name='Отделение')
    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name='ascents', verbose_name='Маршрут')
    planned_start = models.DateTimeField('Плановое начало')
    planned_end = models.DateTimeField('Плановое завершение')
    actual_start = models.DateTimeField('Фактическое начало', null=True, blank=True)
    actual_end = models.DateTimeField('Фактическое завершение', null=True, blank=True)
    # null - восхождение ещё не завершено
    is_successful = models.BooleanField('Успешно для отделения', null=True, blank=True)
    report = models.TextField('Пояснение об отделении', blank=True)
    # Состав на момент планирования хранится отдельно от текущего состава отделения.
    climbers = models.ManyToManyField(Climber, through='AscentParticipant', related_name='ascents',
                                      verbose_name='Участники')

    class Meta:
        verbose_name = 'Восхождение'
        verbose_name_plural = 'Восхождения'
        ordering = ['planned_start']

    def __str__(self):
        return self.title


class AscentParticipant(models.Model):
    OUTCOMES = (
        ('pending', 'Восхождение не завершено'),
        ('success', 'Успешно'),
        ('not_reached', 'Не дошёл до вершины'),
        ('injury', 'Травма'),
        ('missing', 'Пропал без вести'),
        ('death', 'Летальный исход'),
    )
    ascent = models.ForeignKey(Ascent, on_delete=models.CASCADE, related_name='participants',
                               verbose_name='Восхождение')
    climber = models.ForeignKey(Climber, on_delete=models.CASCADE, related_name='participations',
                                verbose_name='Альпинист')
    outcome = models.CharField('Итог для участника', max_length=20, choices=OUTCOMES, default='pending')
    incident = models.TextField('Что случилось', blank=True)
    is_leader = models.BooleanField('Руководитель на восхождении', default=False)

    class Meta:
        verbose_name = 'Участник восхождения'
        verbose_name_plural = 'Участники восхождений'
        constraints = [
            models.UniqueConstraint(fields=['ascent', 'climber'], name='unique_climber_in_group'),
        ]

    def __str__(self):
        return f'{self.climber} - {self.ascent}'
