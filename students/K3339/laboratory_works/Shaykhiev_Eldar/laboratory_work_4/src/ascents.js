export function ascentStatus(ascent) {
  if (ascent.is_successful === true) return 'Успешно'
  if (ascent.is_successful === false) return 'Неуспешно'
  return ascent.actual_start ? 'Началось' : 'Запланировано'
}

export function ascentColor(ascent) {
  if (ascent.is_successful === true) return 'success'
  if (ascent.is_successful === false) return 'error'
  return 'secondary'
}
