<script setup>
import { onMounted, ref } from 'vue'
import { api, errorText, loadProfile, session } from '../api'
import MountainForm from './MountainForm.vue'
import MountainList from './MountainList.vue'

const mountains = ref([])
const error = ref('')
const loading = ref(false)

async function refresh() {
  error.value = ''
  loading.value = true
  try {
    await loadProfile()
    const { data } = await api.get('/api/mountains/')
    mountains.value = data
  } catch (failure) {
    error.value = failure.response?.status === 401 ? 'Сначала войдите в клуб в этой вкладке.' : errorText(failure)
  } finally {
    loading.value = false
  }
}

onMounted(refresh)
</script>

<template>
  <h1>Вершины</h1>
  <p v-if="error" role="alert">{{ error }}</p>
  <template v-if="session.user">
    <button :disabled="loading" @click="refresh">Обновить список</button>
    <MountainList :mountains="mountains" />
    <MountainForm v-if="session.user.is_staff" @created="mountains.push($event)" />
  </template>
</template>
