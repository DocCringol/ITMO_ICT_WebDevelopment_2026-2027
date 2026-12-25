<script setup>
import { ref } from 'vue'
import { api, session } from '../api'
import { catalogs, climberName } from '../catalogs'
import { useLoad } from '../useLoad'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'
import RecordEditor from '../components/RecordEditor.vue'

const props = defineProps({ resource: { type: String, required: true } })
const catalog = catalogs[props.resource]
const endpoint = '/api/' + props.resource + '/'
const rows = ref([])
const options = ref([])
const editing = ref(false)
const lastSaved = ref(null)

const { loading, error, load } = useLoad(async () => {
  const lookup = catalog.lookup ? api.get('/api/' + catalog.lookup + '/') : Promise.resolve({ data: [] })
  const [records, related] = await Promise.all([api.get(endpoint), lookup])
  options.value = related.data
  const names = new Map(related.data.map((record) => [record.id, record.name]))
  rows.value = records.data.map((record) => ({
    ...record,
    name: record.name || climberName(record),
    club_name: names.get(record.club),
    mountain_name: names.get(record.mountain),
  }))
})

async function saved(record) {
  editing.value = false
  lastSaved.value = record
  await load()
}
</script>

<template>
  <div class="page-heading">
    <h1>{{ catalog.title }}</h1>
    <v-btn v-if="catalog.fields && session.user?.is_staff" color="primary" :disabled="loading || !!error"
      @click="editing = true">{{ catalog.add }}</v-btn>
  </div>
  <v-alert v-if="lastSaved" type="success" variant="tonal" class="mb-4" role="status">
    Запись сохранена. <RouterLink :to="'/' + resource + '/' + lastSaved.id">Открыть карточку</RouterLink>
  </v-alert>
  <LoadState :loading="loading" :error="error" @retry="load">
    <v-card class="panel">
      <DataTable :columns="catalog.columns" :rows="rows" :caption="catalog.title">
        <template #cell-name="{ row }"><RouterLink :to="'/' + resource + '/' + row.id">{{ row.name }}</RouterLink></template>
        <template #cell-club_name="{ row }"><RouterLink :to="'/clubs/' + row.club">{{ row.club_name }}</RouterLink></template>
        <template #cell-mountain_name="{ row }"><RouterLink :to="'/mountains/' + row.mountain">{{ row.mountain_name }}</RouterLink></template>
      </DataTable>
    </v-card>
  </LoadState>
  <v-dialog v-model="editing" max-width="530" persistent :aria-label="catalog.add">
    <RecordEditor v-if="editing" :endpoint="endpoint" :title="catalog.add" :fields="catalog.fields"
      :options="options" @saved="saved" @close="editing = false" />
  </v-dialog>
</template>
