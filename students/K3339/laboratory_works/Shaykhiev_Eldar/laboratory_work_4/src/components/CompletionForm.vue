<script setup>
import { reactive, ref } from 'vue'
import { api, errorText } from '../api'
import { climberName } from '../catalogs'

const props = defineProps({ ascent: { type: Object, required: true } })
const emit = defineEmits(['saved', 'close'])
const form = reactive({
  actual_start: props.ascent.actual_start?.replace(' ', 'T') ?? '',
  actual_end: props.ascent.actual_end?.replace(' ', 'T') ?? '',
  is_successful: props.ascent.is_successful,
  report: props.ascent.report,
  participants: props.ascent.participants.map((person) => ({
    climber: person.climber.id,
    outcome: person.outcome === 'pending' ? null : person.outcome,
    incident: person.incident,
  })),
})
const outcomes = [
  { value: 'success', title: 'Успешно' },
  { value: 'not_reached', title: 'Не дошёл до вершины' },
  { value: 'injury', title: 'Травма' },
  { value: 'missing', title: 'Пропал без вести' },
  { value: 'death', title: 'Летальный исход' },
]
const sectionOutcomes = [
  { value: true, title: 'Успешно' },
  { value: false, title: 'Неуспешно' },
]
const error = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  if (form.is_successful === null || form.participants.some((person) => !person.outcome)) {
    error.value = 'Укажите итог отделения и каждого участника.'
    return
  }
  busy.value = true
  error.value = ''
  try {
    const { data } = await api.post('/api/ascents/' + props.ascent.id + '/complete/', form)
    emit('saved', data)
  } catch (failure) {
    error.value = errorText(failure, {
      actual_start: 'Фактическое начало', actual_end: 'Фактическое завершение',
      is_successful: 'Итог отделения', report: 'Пояснение об отделении', participants: 'Участники',
    })
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="panel panel-body">
    <h2>Итоги восхождения</h2>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4 error-text" role="alert">{{ error }}</v-alert>
    <form @submit.prevent="submit">
      <p class="muted mb-3">Фактические даты и время по Москве.</p>
      <div class="form-grid">
        <v-text-field v-model="form.actual_start" label="Фактическое начало" type="datetime-local" required />
        <v-text-field v-model="form.actual_end" label="Фактическое завершение" type="datetime-local" required />
      </div>
      <v-select v-model="form.is_successful" label="Итог отделения" :items="sectionOutcomes" />
      <v-textarea v-model.trim="form.report" label="Пояснение об отделении" rows="2" />
      <section v-for="(person, index) in ascent.participants" :key="person.id" class="mb-2">
        <h3>{{ climberName(person.climber) }}</h3>
        <div class="form-grid">
          <v-select v-model="form.participants[index].outcome"
            :label="'Итог: ' + climberName(person.climber)" :items="outcomes" />
          <v-text-field v-model.trim="form.participants[index].incident"
            :label="'Что случилось: ' + climberName(person.climber)" />
        </div>
      </section>
      <div class="form-actions">
        <v-btn color="primary" type="submit" :loading="busy">Сохранить итоги</v-btn>
        <v-btn variant="text" :disabled="busy" @click="emit('close')">Отмена</v-btn>
      </div>
    </form>
  </v-card>
</template>
