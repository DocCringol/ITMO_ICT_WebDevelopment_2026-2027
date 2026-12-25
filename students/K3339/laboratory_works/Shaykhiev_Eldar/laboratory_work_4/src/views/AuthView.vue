<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, errorText, session, signIn } from '../api'

const props = defineProps({ register: Boolean })
const route = useRoute()
const router = useRouter()
const form = reactive({ username: '', email: '', password: '' })
const error = ref('')
const busy = ref(false)
const labels = { username: 'Логин', email: 'Электронная почта', password: 'Пароль' }

async function submit() {
  error.value = ''
  busy.value = true
  const credentials = { username: form.username, password: form.password }
  try {
    if (props.register) {
      await api.post('/auth/users/', { ...credentials, email: form.email })
      session.message = 'Учётная запись создана. Теперь можно войти.'
      await router.replace({ name: 'login', query: route.query })
    } else {
      await signIn(credentials)
      const next = route.query.next
      await router.replace(typeof next === 'string' && next.startsWith('/') ? next : '/ascents')
    }
  } catch (failure) {
    error.value = errorText(failure, labels)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="panel panel-body auth-panel">
    <h1>{{ register ? 'Регистрация' : 'Вход в клуб' }}</h1>
    <v-alert v-if="session.message && !register" type="info" variant="tonal" class="mb-4" role="status">
      {{ session.message }}
    </v-alert>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4 error-text" role="alert">{{ error }}</v-alert>
    <form @submit.prevent="submit">
      <v-text-field v-model.trim="form.username" label="Логин" autocomplete="username" required />
      <v-text-field v-if="register" v-model.trim="form.email" label="Электронная почта"
        type="email" autocomplete="email" required />
      <v-text-field v-model="form.password" label="Пароль" type="password"
        :autocomplete="register ? 'new-password' : 'current-password'" required />
      <div class="form-actions">
        <v-btn color="primary" type="submit" :loading="busy">{{ register ? 'Создать аккаунт' : 'Войти' }}</v-btn>
        <RouterLink :to="{ name: register ? 'login' : 'register', query: route.query }">
          {{ register ? 'Уже есть аккаунт' : 'Зарегистрироваться' }}
        </RouterLink>
      </div>
    </form>
  </v-card>
</template>
