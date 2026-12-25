<script setup>
import { reactive, ref } from 'vue'
import { api, errorText } from '../api'

const props = defineProps({
  endpoint: { type: String, required: true },
  title: { type: String, required: true },
  fields: { type: Array, required: true },
  record: Object,
  options: { type: Array, default: () => [] },
})
const emit = defineEmits(['saved', 'close'])
const form = reactive(Object.fromEntries(props.fields.map(({ key, type }) => {
  const value = props.record?.[key]
  return [key, type === 'select' ? (value?.id ?? value ?? null) : (value ?? '')]
})))
const error = ref('')
const busy = ref(false)
const labels = Object.fromEntries(props.fields.map(({ key, label }) => [key, label]))

async function save() {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    const id = props.record?.id
    const { data } = id
      ? await api.patch(props.endpoint + id + '/', form)
      : await api.post(props.endpoint, form)
    emit('saved', data)
  } catch (failure) {
    error.value = errorText(failure, labels)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="panel panel-body">
    <h2>{{ title }}</h2>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4 error-text" role="alert">{{ error }}</v-alert>
    <form @submit.prevent="save">
      <template v-for="{ key, type, label } in fields" :key="key">
        <v-select v-if="type === 'select'" v-model="form[key]" :label="label" :items="options"
          item-title="name" item-value="id" required />
        <v-text-field v-else v-model.trim="form[key]" :label="label" :type="type || 'text'"
          :min="type === 'number' ? 1 : undefined" required />
      </template>
      <div class="form-actions">
        <v-btn color="primary" type="submit" :loading="busy">Сохранить</v-btn>
        <v-btn variant="text" :disabled="busy" @click="emit('close')">Отмена</v-btn>
      </div>
    </form>
  </v-card>
</template>
