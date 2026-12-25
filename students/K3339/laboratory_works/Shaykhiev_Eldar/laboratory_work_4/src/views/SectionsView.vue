<script setup>
import { computed, reactive, ref } from 'vue'
import { api, errorText, session } from '../api'
import { climberName } from '../catalogs'
import { useLoad } from '../useLoad'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'

const sections = ref([])
const climbers = ref([])
const editing = ref(false)
const editingId = ref(null)
const saving = ref(false)
const saveError = ref('')
const form = reactive({ name: '', climbers: [], leader: null })
const members = computed(() => climbers.value.filter((climber) => form.climbers.includes(climber.id)))
const columns = computed(() => {
  const headers = [
    ['name', 'Отделение'], ['leader', 'Руководитель'], ['climbers', 'Состав'], ['ascents_count', 'Восхождений'],
  ]
  if (session.user?.is_staff) headers.push(['edit', 'Действия'])
  return headers
})
const names = computed(() => new Map(climbers.value.map((climber) => [climber.id, climberName(climber)])))

const { loading, error, load } = useLoad(async () => {
  const [sectionList, climberList] = await Promise.all([api.get('/api/sections/'), api.get('/api/climbers/')])
  sections.value = sectionList.data
  climbers.value = climberList.data
})

function openEditor(section) {
  editingId.value = section?.id ?? null
  form.name = section?.name ?? ''
  form.climbers = section ? [...section.climbers] : []
  form.leader = section?.leader ?? null
  saveError.value = ''
  editing.value = true
}

function setMembers(ids) {
  form.climbers = ids
  if (!ids.includes(form.leader)) form.leader = null
}

async function save() {
  if (saving.value) return
  if (!form.climbers.includes(form.leader)) {
    saveError.value = 'Выберите участников и руководителя отделения.'
    return
  }
  saving.value = true
  saveError.value = ''
  try {
    if (editingId.value) await api.patch('/api/sections/' + editingId.value + '/', form)
    else await api.post('/api/sections/', form)
    editing.value = false
    await load()
  } catch (failure) {
    saveError.value = errorText(failure, { name: 'Название', climbers: 'Состав', leader: 'Руководитель' })
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="page-heading">
    <h1>Отделения</h1>
    <v-btn v-if="session.user?.is_staff" color="primary" :disabled="loading || !!error" @click="openEditor()">
      Создать отделение
    </v-btn>
  </div>
  <LoadState :loading="loading" :error="error" @retry="load">
    <v-card class="panel">
      <DataTable :columns="columns" :rows="sections" caption="Отделения">
        <template #cell-leader="{ row }">{{ names.get(row.leader) ?? '—' }}</template>
        <template #cell-climbers="{ row }">{{ row.climbers.map((id) => names.get(id)).join(', ') || '—' }}</template>
        <template #cell-edit="{ row }"><v-btn variant="text" @click="openEditor(row)">Редактировать</v-btn></template>
      </DataTable>
    </v-card>
  </LoadState>
  <v-dialog v-model="editing" max-width="660" persistent aria-label="Состав отделения">
    <v-card v-if="editing" class="panel panel-body">
      <h2>{{ editingId ? 'Редактировать отделение' : 'Создать отделение' }}</h2>
      <v-alert v-if="saveError" type="error" variant="tonal" class="mb-4 error-text" role="alert">{{ saveError }}</v-alert>
      <form @submit.prevent="save">
        <v-text-field v-model.trim="form.name" label="Название отделения" required />
        <v-select :model-value="form.climbers" label="Участники" :items="climbers" :item-title="climberName"
          item-value="id" multiple chips closable-chips @update:model-value="setMembers" />
        <v-select v-model="form.leader" label="Руководитель" :items="members" :item-title="climberName"
          item-value="id" :disabled="!members.length" />
        <div class="form-actions">
          <v-btn color="primary" type="submit" :loading="saving">Сохранить</v-btn>
          <v-btn variant="text" :disabled="saving" @click="editing = false">Отмена</v-btn>
        </div>
      </form>
    </v-card>
  </v-dialog>
</template>
