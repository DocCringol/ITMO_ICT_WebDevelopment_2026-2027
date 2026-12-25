<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, session } from '../api'
import { ascentColor, ascentStatus } from '../ascents'
import { useLoad } from '../useLoad'
import DataTable from '../components/DataTable.vue'
import AscentForm from '../components/AscentForm.vue'
import LoadState from '../components/LoadState.vue'

const router = useRouter()
const rows = ref([])
const routes = ref([])
const sections = ref([])
const creating = ref(false)
const columns = [
  ['title', 'Восхождение'], ['section_name', 'Отделение'], ['route_name', 'Маршрут'], ['planned_start', 'Плановое начало'],
  ['members', 'Участников'], ['status', 'Итог'],
]

const { loading, error, load } = useLoad(async () => {
  const [ascents, routeList, mountainList, sectionList] = await Promise.all([
    api.get('/api/ascents/'),
    api.get('/api/routes/'),
    api.get('/api/mountains/'),
    session.user?.is_staff ? api.get('/api/sections/') : Promise.resolve({ data: [] }),
  ])
  const mountains = new Map(mountainList.data.map((mountain) => [mountain.id, mountain.name]))
  routes.value = routeList.data.map((route) => ({
    ...route,
    label: mountains.get(route.mountain) + ' · ' + route.name,
  }))
  const routeById = new Map(routes.value.map((route) => [route.id, route.label]))
  rows.value = ascents.data.map((ascent) => ({
    ...ascent, route_name: routeById.get(ascent.route), members: ascent.climbers.length,
  }))
  sections.value = sectionList.data.filter((section) => section.climbers.includes(section.leader))
})

function created(id) {
  creating.value = false
  router.push('/ascents/' + id)
}
</script>

<template>
  <div class="page-heading">
    <h1>Восхождения</h1>
    <v-btn v-if="session.user?.is_staff" color="primary" :disabled="loading || !!error"
      @click="creating = true">Запланировать восхождение</v-btn>
  </div>
  <LoadState :loading="loading" :error="error" @retry="load">
    <v-card class="panel">
      <DataTable :columns="columns" :rows="rows" caption="Восхождения">
        <template #cell-title="{ row }"><RouterLink :to="'/ascents/' + row.id">{{ row.title }}</RouterLink></template>
        <template #cell-route_name="{ row }"><RouterLink :to="'/routes/' + row.route">{{ row.route_name }}</RouterLink></template>
        <template #cell-status="{ row }"><v-chip size="small" :color="ascentColor(row)">{{ ascentStatus(row) }}</v-chip></template>
      </DataTable>
    </v-card>
  </LoadState>
  <v-dialog v-model="creating" max-width="660" persistent aria-label="Запланировать восхождение">
    <AscentForm v-if="creating" :routes="routes" :sections="sections" @close="creating = false" @created="created" />
  </v-dialog>
</template>
