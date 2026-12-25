import { onMounted, ref } from 'vue'
import { errorText } from './api'

export function useLoad(action) {
  const loading = ref(true)
  const error = ref('')

  async function load() {
    loading.value = true
    error.value = ''
    try {
      await action()
    } catch (failure) {
      error.value = errorText(failure)
    } finally {
      loading.value = false
    }
  }

  onMounted(load)
  return { loading, error, load }
}
