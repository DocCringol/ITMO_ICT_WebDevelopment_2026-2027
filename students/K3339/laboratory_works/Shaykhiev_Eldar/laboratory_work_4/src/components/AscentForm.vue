<script setup>
import { reactive, ref } from 'vue'
import { api, errorText } from '../api'

defineProps({
  routes: { type: Array, required: true },
  sections: { type: Array, required: true },
})
const emit = defineEmits(['created', 'close'])
const form = reactive({ title: '', route: null, planned_start: '', planned_end: '', section: null })
const error = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  if (!form.route || !form.section) {
    error.value = 'Выберите маршрут и отделение.'
    return
  }
  busy.value = true
  error.value = ''
  try {
    const { data } = await api.post('/api/ascents/', form)
    emit('created', data.id)
  } catch (failure) {
    error.value = errorText(failure, {
      title: 'Название восхождения', route: 'Маршрут', planned_start: 'Плановое начало',
      planned_end: 'Плановое завершение', section: 'Отделение',
    })
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="panel panel-body">
    <h2>Запланировать восхождение</h2>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4 error-text" role="alert">{{ error }}</v-alert>
    <form @submit.prevent="submit">
      <v-text-field v-model.trim="form.title" label="Название восхождения" required />
      <v-select v-model="form.route" label="Маршрут" :items="routes" item-title="label" item-value="id" />
      <v-select v-model="form.section" label="Отделение" :items="sections" item-title="name" item-value="id" />
      <p v-if="!sections.length" class="mb-4">
        <RouterLink to="/sections">Добавить отделение с руководителем</RouterLink>
      </p>
      <p class="muted mb-3">Плановые даты и время по Москве.</p>
      <div class="form-grid">
        <v-text-field v-model="form.planned_start" label="Плановое начало" type="datetime-local" required />
        <v-text-field v-model="form.planned_end" label="Плановое завершение" type="datetime-local" required />
      </div>
      <div class="form-actions">
        <v-btn color="primary" type="submit" :loading="busy" :disabled="!sections.length">Запланировать</v-btn>
        <v-btn variant="text" :disabled="busy" @click="emit('close')">Отмена</v-btn>
      </div>
    </form>
  </v-card>
</template>
