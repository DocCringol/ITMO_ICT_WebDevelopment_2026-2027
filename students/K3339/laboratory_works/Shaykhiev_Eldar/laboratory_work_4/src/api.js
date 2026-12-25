import axios from 'axios'
import { reactive } from 'vue'

export const session = reactive({
  token: sessionStorage.getItem('climbing-token'),
  user: null,
  message: '',
})

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  timeout: 10000,
})

function saveToken(token) {
  session.token = token
  if (token) sessionStorage.setItem('climbing-token', token)
  else sessionStorage.removeItem('climbing-token')
}

export function clearSession(message = '') {
  session.message = message
  saveToken(null)
  session.user = null
}

api.interceptors.request.use((config) => {
  if (session.token) config.headers.set('Authorization', 'Token ' + session.token)
  return config
})

api.interceptors.response.use(undefined, (error) => {
  const sentToken = error.config?.headers.get('Authorization')
  if (error.response?.status === 401 && session.token && sentToken === 'Token ' + session.token) {
    clearSession('Сеанс закончился. Войдите снова.')
  }
  return Promise.reject(error)
})

export async function loadProfile() {
  const { data } = await api.get('/auth/users/me/')
  session.user = data
}

export async function signIn(credentials) {
  const { data } = await api.post('/auth/token/login/', credentials)
  saveToken(data.auth_token)
  session.message = ''
  try {
    await loadProfile()
  } catch (error) {
    clearSession()
    throw error
  }
}

export async function signOut() {
  await api.post('/auth/token/logout/')
  clearSession()
}

export function errorText(error, labels = {}) {
  const response = error.response
  if (!response) return 'Сервер не отвечает. Проверьте, что API запущен.'
  if (response.status === 403) return 'У вашей учётной записи нет прав на это действие.'
  if (response.status === 404) return 'Запись не найдена.'
  if (response.status >= 500) return 'Ошибка сервера. Повторите попытку позже.'
  if (typeof response.data?.detail === 'string') return response.data.detail
  if (response.data && typeof response.data === 'object') {
    const messages = Object.entries(response.data).map(([field, value]) => {
      const prefix = field === 'non_field_errors' ? '' : (labels[field] || field) + ': '
      const details = Array.isArray(value) && value.every((item) => typeof item === 'string')
        ? value.join(' ')
        : JSON.stringify(value)
      return prefix + details
    })
    if (messages.length) return messages.join('\n')
  }
  return 'Запрос не выполнен.'
}
