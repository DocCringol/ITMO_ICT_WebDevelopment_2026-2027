<script setup>
import { reactive, ref } from 'vue'
import { api, errorText } from '../api'

const emit = defineEmits(['created'])
const form = reactive({ name: '', height: '', country: '', region: '' })
const error = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  error.value = ''
  busy.value = true
  try {
    const { data } = await api.post('/api/mountains/', form)
    emit('created', data)
    Object.assign(form, { name: '', height: '', country: '', region: '' })
  } catch (failure) {
    error.value = errorText(failure)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <h2>Добавить вершину</h2>
  <p v-if="error" role="alert">{{ error }}</p>
  <form @submit.prevent="submit">
    <label>Название <input v-model.trim="form.name" required></label>
    <label>Высота, м <input v-model.number="form.height" type="number" min="1" required></label>
    <label>Страна <input v-model.trim="form.country" required></label>
    <label>Район <input v-model.trim="form.region" required></label>
    <button type="submit" :disabled="busy">Добавить</button>
  </form>
</template>
