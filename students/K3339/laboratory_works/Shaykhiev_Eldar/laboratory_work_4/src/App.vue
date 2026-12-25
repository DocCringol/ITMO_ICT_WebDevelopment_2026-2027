<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorText, session, signOut } from './api'

const router = useRouter()
const route = useRoute()
const logoutError = ref('')
const leaving = ref(false)
const navigation = [
  ['/ascents', 'Восхождения'],
  ['/sections', 'Отделения'],
  ['/mountains', 'Вершины'],
  ['/routes', 'Маршруты'],
  ['/climbers', 'Альпинисты'],
  ['/clubs', 'Клубы'],
  ['/reports', 'Отчёты'],
]

watch(() => session.user, (user) => {
  if (!user && !route.meta.guest) {
    router.replace({ name: 'login', query: session.message ? { next: route.fullPath } : {} })
  }
})

async function logout() {
  leaving.value = true
  logoutError.value = ''
  try {
    await signOut()
  } catch (error) {
    if (session.user) logoutError.value = errorText(error)
  } finally {
    leaving.value = false
  }
}
</script>

<template>
  <v-app>
    <header class="topbar">
      <div class="topbar-inner">
        <RouterLink class="brand" to="/">
          <span class="brand-mark" aria-hidden="true">▲</span>
          Альпинистский клуб
        </RouterLink>
        <div v-if="session.user" class="account">
          <RouterLink to="/profile">Профиль</RouterLink>
          <v-btn variant="text" size="small" :loading="leaving" @click="logout">Выйти</v-btn>
        </div>
      </div>
    </header>
    <div v-if="session.user" class="nav-bar">
      <nav class="navigation" aria-label="Разделы клуба">
        <RouterLink v-for="[path, label] in navigation" :key="path" :to="path"
          :class="{ active: route.path === path || route.path.startsWith(path + '/') }"
          :aria-current="route.path === path ? 'page' : undefined">
          {{ label }}
        </RouterLink>
      </nav>
    </div>
    <v-main tag="div">
      <main class="workspace">
        <v-alert v-if="logoutError && session.user" type="error" variant="tonal" class="mb-4" role="alert">
          {{ logoutError }}
        </v-alert>
        <RouterView v-slot="{ Component }">
          <component :is="Component" :key="route.path" />
        </RouterView>
      </main>
    </v-main>
  </v-app>
</template>
