<script setup>
import { reactive, ref } from 'vue'
import { api, clearSession, errorText, loadProfile, session } from '../api'

const profile = reactive({
  first_name: session.user.first_name,
  last_name: session.user.last_name,
  email: session.user.email,
})
const loginForm = reactive({ new_username: session.user.username, current_password: '' })
const passwordForm = reactive({ current_password: '', new_password: '', repeat: '' })
const error = ref('')
const notice = ref('')
const saving = ref('')
const labels = {
  first_name: 'Имя', last_name: 'Фамилия', email: 'Электронная почта',
  new_username: 'Новый логин', current_password: 'Текущий пароль', new_password: 'Новый пароль',
}

async function save(section, action) {
  error.value = ''
  notice.value = ''
  saving.value = section
  try {
    await action()
  } catch (failure) {
    error.value = errorText(failure, labels)
  } finally {
    saving.value = ''
  }
}

function saveProfile() {
  return save('profile', async () => {
    const { data } = await api.patch('/auth/users/me/', profile)
    session.user = data
    notice.value = 'Данные профиля сохранены.'
  })
}

function changeLogin() {
  return save('login', async () => {
    await api.post('/auth/users/set_username/', loginForm)
    loginForm.current_password = ''
    await loadProfile()
    notice.value = 'Логин изменён.'
  })
}

function changePassword() {
  if (passwordForm.new_password !== passwordForm.repeat) {
    notice.value = ''
    error.value = 'Новые пароли не совпадают.'
    return
  }
  return save('password', async () => {
    const { current_password, new_password } = passwordForm
    await api.post('/auth/users/set_password/', { current_password, new_password })
    clearSession('Пароль изменён. Войдите с новым паролем.')
  })
}
</script>

<template>
  <div class="page-heading">
    <div>
      <h1>Профиль</h1>
      <p class="muted mt-2">{{ session.user?.username }} · {{ session.user?.is_staff ? 'Администратор клуба' : 'Участник' }}</p>
    </div>
  </div>
  <v-alert v-if="error" type="error" variant="tonal" class="mb-4 error-text" role="alert">{{ error }}</v-alert>
  <v-alert v-if="notice" type="success" variant="tonal" class="mb-4" role="status">{{ notice }}</v-alert>
  <div class="profile-grid">
    <v-card class="panel panel-body">
      <h2>Личные данные</h2>
      <form @submit.prevent="saveProfile">
        <v-text-field v-model.trim="profile.first_name" label="Имя" autocomplete="given-name" />
        <v-text-field v-model.trim="profile.last_name" label="Фамилия" autocomplete="family-name" />
        <v-text-field v-model.trim="profile.email" label="Электронная почта" type="email" autocomplete="email" />
        <v-btn color="primary" type="submit" :loading="saving === 'profile'" :disabled="!!saving">Сохранить данные</v-btn>
      </form>
    </v-card>
    <v-card class="panel panel-body">
      <h2>Смена логина</h2>
      <form @submit.prevent="changeLogin">
        <v-text-field v-model.trim="loginForm.new_username" label="Новый логин" autocomplete="username" required />
        <v-text-field v-model="loginForm.current_password" label="Текущий пароль для смены логина"
          type="password" autocomplete="current-password" required />
        <v-btn color="primary" type="submit" :loading="saving === 'login'" :disabled="!!saving">Изменить логин</v-btn>
      </form>
    </v-card>
    <v-card class="panel panel-body">
      <h2>Смена пароля</h2>
      <form @submit.prevent="changePassword">
        <v-text-field v-model="passwordForm.current_password" label="Текущий пароль"
          type="password" autocomplete="current-password" required />
        <v-text-field v-model="passwordForm.new_password" label="Новый пароль"
          type="password" autocomplete="new-password" required />
        <v-text-field v-model="passwordForm.repeat" label="Повтор нового пароля"
          type="password" autocomplete="new-password" required />
        <v-btn color="primary" type="submit" :loading="saving === 'password'" :disabled="!!saving">Изменить пароль</v-btn>
      </form>
    </v-card>
  </div>
</template>
