export function climberName(climber) {
  return [climber.last_name, climber.first_name].filter(Boolean).join(' ')
}

export const mountainFields = [
  { key: 'name', label: 'Название' },
  { key: 'height', label: 'Высота, м', type: 'number' },
  { key: 'country', label: 'Страна' },
  { key: 'region', label: 'Район' },
]

const climberFields = [
  { key: 'last_name', label: 'Фамилия' },
  { key: 'first_name', label: 'Имя' },
  { key: 'club', label: 'Клуб', type: 'select' },
  { key: 'phone', label: 'Телефон', type: 'tel' },
  { key: 'address', label: 'Адрес' },
]

export const catalogs = {
  mountains: {
    title: 'Вершины',
    add: 'Добавить вершину',
    columns: [['name', 'Вершина'], ['height', 'Высота, м'], ['country', 'Страна'], ['region', 'Район']],
    fields: mountainFields,
    facts: [['height', 'Высота, м'], ['country', 'Страна'], ['region', 'Район']],
  },
  climbers: {
    title: 'Альпинисты',
    add: 'Добавить альпиниста',
    lookup: 'clubs',
    columns: [['name', 'Альпинист'], ['club_name', 'Клуб'], ['phone', 'Телефон']],
    fields: climberFields,
    facts: [['club', 'Клуб'], ['phone', 'Телефон'], ['address', 'Адрес']],
  },
  clubs: {
    title: 'Клубы',
    columns: [['name', 'Клуб'], ['city', 'Город'], ['country', 'Страна'], ['contact_person', 'Контактное лицо']],
    facts: [['city', 'Город'], ['country', 'Страна'], ['contact_person', 'Контактное лицо'],
      ['email', 'Электронная почта'], ['phone', 'Телефон']],
  },
  routes: {
    title: 'Маршруты',
    lookup: 'mountains',
    columns: [['name', 'Маршрут'], ['mountain_name', 'Вершина'], ['duration_days', 'Дней в пути']],
    facts: [['mountain', 'Вершина'], ['duration_days', 'Дней в пути'], ['description', 'Описание']],
  },
}
