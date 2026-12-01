# Практика 3.1: создание объектов и запросы через ORM.
# Запуск из папки проекта: python practice_3_1.py
import os
from datetime import date

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project_shaykhiev.settings')
django.setup()

from django.db.models import Count, Max, Min  # noqa: E402

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership  # noqa: E402

print('=== Задание 1. Создание владельцев, машин, удостоверений и владений')

# Повторный запуск не должен плодить дубли
if not CarOwner.objects.filter(username='sidorov').exists():
    sidorov = CarOwner.objects.create(username='sidorov', last_name='Сидоров', first_name='Олег',
                                      birth_date=date(1982, 1, 20), nationality='русский')
    orlova = CarOwner.objects.create(username='orlova', last_name='Орлова', first_name='Мария',
                                     birth_date=date(1993, 7, 8), nationality='русская')
    volkov = CarOwner.objects.create(username='volkov', last_name='Волков', first_name='Игорь',
                                     birth_date=date(1975, 3, 14), nationality='русский')
    garipov = CarOwner.objects.create(username='garipov', last_name='Гарипов', first_name='Тимур',
                                      birth_date=date(1989, 12, 1), nationality='татарин')
    belova = CarOwner.objects.create(username='belova', last_name='Белова', first_name='Елена',
                                     birth_date=date(1998, 5, 25), nationality='русская')
    zaitsev = CarOwner.objects.create(username='zaitsev', last_name='Зайцев', first_name='Олег',
                                      birth_date=date(1970, 10, 10), nationality='русский')
    kim = CarOwner.objects.create(username='kim', last_name='Ким', first_name='Виктор',
                                  birth_date=date(1986, 8, 3), nationality='кореец')

    corolla = Car.objects.create(license_plate='Т100ТТ78', brand='Toyota', model='Corolla', color='серебристый')
    rav4 = Car.objects.create(license_plate='Т200ТТ78', brand='Toyota', model='RAV4', color='красный')
    mazda = Car.objects.create(license_plate='С300СС78', brand='Mazda', model='6', color='красный')
    focus = Car.objects.create(license_plate='У400УУ78', brand='Ford', model='Focus', color='синий')
    granta = Car.objects.create(license_plate='Х500ХХ78', brand='Lada', model='Granta', color='белый')
    camry = Car.objects.create(license_plate='А600АА78', brand='Toyota', model='Camry', color='чёрный')

    DriverLicense.objects.create(owner=sidorov, number='7801000001', type='B', issue_date=date(2001, 3, 1))
    DriverLicense.objects.create(owner=orlova, number='7801000002', type='B', issue_date=date(2012, 6, 15))
    DriverLicense.objects.create(owner=volkov, number='7801000003', type='C', issue_date=date(1995, 9, 9))
    DriverLicense.objects.create(owner=garipov, number='7801000004', type='B', issue_date=date(2008, 2, 20))
    DriverLicense.objects.create(owner=belova, number='7801000005', type='B', issue_date=date(2017, 11, 11))
    DriverLicense.objects.create(owner=zaitsev, number='7801000006', type='D', issue_date=date(1990, 4, 4))
    DriverLicense.objects.create(owner=kim, number='7801000007', type='A', issue_date=date(2005, 7, 7))

    # Связь М:М задаётся через ассоциативную сущность, чтобы сохранить даты владения
    Ownership.objects.create(owner=sidorov, car=corolla, start_date=date(2010, 2, 1), end_date=date(2015, 5, 1))
    Ownership.objects.create(owner=sidorov, car=rav4, start_date=date(2015, 6, 1))
    Ownership.objects.create(owner=orlova, car=corolla, start_date=date(2015, 6, 10))
    Ownership.objects.create(owner=volkov, car=mazda, start_date=date(2010, 9, 1), end_date=date(2019, 1, 1))
    Ownership.objects.create(owner=volkov, car=focus, start_date=date(2019, 2, 1), end_date=date(2022, 3, 1))
    Ownership.objects.create(owner=volkov, car=granta, start_date=date(2022, 4, 1))
    Ownership.objects.create(owner=garipov, car=mazda, start_date=date(2019, 2, 15))
    Ownership.objects.create(owner=belova, car=focus, start_date=date(2022, 3, 20))
    Ownership.objects.create(owner=zaitsev, car=camry, start_date=date(2010, 1, 15), end_date=date(2020, 1, 15))
    Ownership.objects.create(owner=kim, car=camry, start_date=date(2020, 2, 1))

for owner in CarOwner.objects.filter(licenses__isnull=False).distinct():
    cars = ', '.join(str(o.car) for o in owner.ownerships.all())
    print(f'{owner}: удостоверение {owner.licenses.first().number}; машины: {cars}')

print('\n=== Задание 2. Фильтрация')

print('Машины марки Toyota:')
print(Car.objects.filter(brand='Toyota'))

print('Владельцы с именем Олег:')
print(CarOwner.objects.filter(first_name='Олег'))

print('Удостоверение случайного владельца по его id:')
owner_id = CarOwner.objects.filter(licenses__isnull=False).order_by('?').first().id
print(owner_id, DriverLicense.objects.get(owner_id=owner_id))

print('Владельцы красных машин:')
print(CarOwner.objects.filter(cars__color='красный').distinct())

print('Владельцы, начавшие владеть машиной в 2010 году:')
print(CarOwner.objects.filter(ownerships__start_date__year=2010).distinct())

print('\n=== Задание 3. Агрегация и аннотация')

print('Дата выдачи самого старого удостоверения:')
print(DriverLicense.objects.aggregate(oldest=Min('issue_date')))

print('Самая поздняя дата владения машиной модели Camry:')
print(Ownership.objects.filter(car__model='Camry').aggregate(latest=Max('start_date')))

print('Количество машин у каждого водителя:')
for owner in CarOwner.objects.filter(licenses__isnull=False).annotate(cars_count=Count('cars', distinct=True)):
    print(f'  {owner}: {owner.cars_count}')

print('Количество машин каждой марки:')
for row in Car.objects.values('brand').annotate(count=Count('id')).order_by('brand'):
    print(f"  {row['brand']}: {row['count']}")

print('Автовладельцы по дате выдачи удостоверения:')
for owner in CarOwner.objects.filter(licenses__isnull=False).order_by('licenses__issue_date').distinct():
    print(f'  {owner.licenses.first().issue_date} {owner}')
