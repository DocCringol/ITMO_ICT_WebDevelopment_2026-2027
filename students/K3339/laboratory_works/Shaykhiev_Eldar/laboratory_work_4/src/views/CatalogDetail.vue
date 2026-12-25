<script setup>
import { computed, ref } from 'vue'
import { api, session } from '../api'
import { catalogs, climberName } from '../catalogs'
import { useLoad } from '../useLoad'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'
import RecordEditor from '../components/RecordEditor.vue'

const props = defineProps({
  resource: { type: String, required: true },
  id: { type: String, required: true },
})
const catalog = catalogs[props.resource]
const endpoint = '/api/' + props.resource + '/'
const record = ref(null)
const options = ref([])
const editing = ref(false)
const notice = ref('')
const title = computed(() => record.value?.name || (record.value ? climberName(record.value) : catalog.title))

const { loading, error, load } = useLoad(async () => {
  const lookup = catalog.fields && catalog.lookup && session.user?.is_staff
    ? api.get('/api/' + catalog.lookup + '/')
    : Promise.resolve({ data: [] })
  const [detail, related] = await Promise.all([api.get(endpoint + props.id + '/'), lookup])
  record.value = detail.data
  options.value = related.data
})

async function saved() {
  editing.value = false
  notice.value = 'Изменения сохранены.'
  await load()
}
</script>

<template>
  <RouterLink class="back-link" :to="'/' + resource">{{ catalog.title }}</RouterLink>
  <div class="page-heading">
    <h1>{{ title }}</h1>
    <v-btn v-if="catalog.fields && session.user?.is_staff && record" color="primary"
      :disabled="loading" @click="editing = true">Редактировать</v-btn>
  </div>
  <v-alert v-if="notice" type="success" variant="tonal" class="mb-4" role="status">{{ notice }}</v-alert>
  <LoadState :loading="loading" :error="error" @retry="load">
    <template v-if="record">
      <v-card class="panel panel-body">
        <dl class="facts">
          <div v-for="[key, label] in catalog.facts" :key="key">
            <dt>{{ label }}</dt>
            <dd>
              <RouterLink v-if="key === 'club'" :to="'/clubs/' + record.club.id">{{ record.club.name }}</RouterLink>
              <RouterLink v-else-if="key === 'mountain'" :to="'/mountains/' + record.mountain.id">{{ record.mountain.name }}</RouterLink>
              <template v-else>{{ record[key] || '—' }}</template>
            </dd>
          </div>
        </dl>
      </v-card>
      <v-card v-if="record.routes" class="panel">
        <h2 class="panel-body mb-0">Маршруты</h2>
        <DataTable :columns="[['name', 'Маршрут'], ['duration_days', 'Дней в пути']]"
          :rows="record.routes" caption="Маршруты вершины">
          <template #cell-name="{ row }"><RouterLink :to="'/routes/' + row.id">{{ row.name }}</RouterLink></template>
        </DataTable>
      </v-card>
      <v-card v-if="record.climbers" class="panel">
        <h2 class="panel-body mb-0">Альпинисты клуба</h2>
        <DataTable :columns="[['name', 'Альпинист'], ['phone', 'Телефон']]"
          :rows="record.climbers" caption="Альпинисты клуба">
          <template #cell-name="{ row }"><RouterLink :to="'/climbers/' + row.id">{{ climberName(row) }}</RouterLink></template>
        </DataTable>
      </v-card>
      <v-card v-if="record.ascents" class="panel">
        <h2 class="panel-body mb-0">История восхождений</h2>
        <DataTable :columns="[['title', 'Восхождение'], ['mountain', 'Вершина'], ['planned_start', 'Плановое начало'], ['outcome', 'Итог']]"
          :rows="record.ascents" caption="История восхождений">
          <template #cell-title="{ row }"><RouterLink :to="'/ascents/' + row.ascent">{{ row.title }}</RouterLink></template>
        </DataTable>
      </v-card>
    </template>
  </LoadState>
  <v-dialog v-model="editing" max-width="530" persistent aria-label="Редактирование записи">
    <RecordEditor v-if="editing" :endpoint="endpoint" title="Редактирование записи" :fields="catalog.fields"
      :record="record" :options="options" @saved="saved" @close="editing = false" />
  </v-dialog>
</template>
