<script setup>
import { computed, ref } from 'vue'
import { api, errorText } from '../api'
import { climberName } from '../catalogs'
import DataTable from '../components/DataTable.vue'

const reports = [
  { title: 'Альпинисты за период', value: 'analytics/climbers-in-period', period: true,
    columns: [['climber', 'Альпинист'], ['phone', 'Телефон']] },
  { title: 'Восхождения за период', value: 'analytics/ascents-in-period', period: true,
    columns: [['title', 'Восхождение'], ['section_name', 'Отделение'], ['mountain', 'Вершина'],
      ['actual_start', 'Начало'], ['actual_end', 'Завершение']] },
  { title: 'Сколько альпинистов побывало на каждой вершине', value: 'analytics/climbers-per-mountain',
    columns: [['mountain', 'Вершина'], ['height', 'Высота, м'], ['climbers_count', 'Альпинистов']] },
  { title: 'Вершины без восхождений', value: 'analytics/mountains-without-ascents',
    columns: [['name', 'Вершина'], ['height', 'Высота, м'], ['country', 'Страна'], ['region', 'Район']] },
  { title: 'Число восхождений альпиниста на каждую вершину', value: 'analytics/climber-mountain-ascents',
    columns: [['climber', 'Альпинист'], ['mountain', 'Вершина'], ['ascents_count', 'Восхождений']] },
  { title: 'Отчёт по отделениям на вершинах за период', value: 'reports/mountains', period: true },
]
const mountainColumns = [
  ['title', 'Восхождение'], ['section_name', 'Отделение'], ['route', 'Маршрут'], ['actual_start', 'Начало'], ['actual_end', 'Завершение'],
  ['members_count', 'Участников'], ['is_successful', 'Итог'],
]
const selection = ref(reports[0].value)
const report = computed(() => reports.find((item) => item.value === selection.value))
const from = ref('')
const to = ref('')
const data = ref(null)
const busy = ref(false)
const error = ref('')

function resetResult() {
  data.value = null
  error.value = ''
}

async function run() {
  if (busy.value) return
  resetResult()
  if (report.value.period && (!from.value || !to.value || from.value > to.value)) {
    error.value = 'Укажите начало и конец периода в правильном порядке.'
    return
  }
  busy.value = true
  try {
    const params = report.value.period ? { from: from.value, to: to.value } : {}
    const response = await api.get('/api/' + selection.value + '/', { params })
    data.value = response.data
  } catch (failure) {
    error.value = errorText(failure)
  } finally {
    busy.value = false
  }
}

function mountainName(row) {
  return row.route?.mountain?.name ?? row.mountain
}
</script>

<template>
  <div class="page-heading"><h1>Отчёты</h1></div>
  <v-card class="panel panel-body">
    <form @submit.prevent="run">
      <v-select v-model="selection" :items="reports" label="Отчёт" :disabled="busy" @update:model-value="resetResult" />
      <div v-if="report.period" class="form-grid">
        <v-text-field v-model="from" type="date" label="Начало периода" :disabled="busy" required @update:model-value="resetResult" />
        <v-text-field v-model="to" type="date" label="Конец периода" :disabled="busy" required @update:model-value="resetResult" />
      </div>
      <v-btn color="primary" type="submit" :loading="busy">Построить отчёт</v-btn>
    </form>
  </v-card>
  <v-alert v-if="error" type="error" variant="tonal" class="mt-4" role="alert">{{ error }}</v-alert>
  <v-card v-if="data && report.columns" class="panel">
    <h2 class="panel-body mb-0">{{ report.title }}</h2>
    <DataTable :columns="report.columns" :rows="data" :caption="report.title" empty="Записей по запросу нет.">
      <template #cell-climber="{ row }">
        <RouterLink :to="'/climbers/' + (row.climber_id ?? row.id)">{{ row.climber || climberName(row) }}</RouterLink>
      </template>
      <template #cell-title="{ row }"><RouterLink :to="'/ascents/' + row.id">{{ row.title }}</RouterLink></template>
      <template #cell-mountain="{ row }">{{ mountainName(row) }}</template>
    </DataTable>
  </v-card>
  <template v-else-if="data">
    <div class="mt-6 mb-4">
      <h2 class="mb-1">{{ report.title }}</h2>
      <p class="muted">{{ data.from }} — {{ data.to }} · Всего участий: {{ data.total_participants }}</p>
    </div>
    <p v-if="!data.mountains.length" class="muted">За этот период восхождений нет.</p>
    <v-card v-for="(mountain, index) in data.mountains" :key="index" class="panel">
      <h3 class="panel-body mb-0">{{ mountain.mountain }} · {{ mountain.height }} м</h3>
      <DataTable :columns="mountainColumns" :rows="mountain.ascents" :caption="'Отделения на вершине ' + mountain.mountain">
        <template #cell-title="{ row }"><RouterLink :to="'/ascents/' + row.id">{{ row.title }}</RouterLink></template>
        <template #cell-is_successful="{ row }">
          {{ row.is_successful === null ? 'Итог не указан' : row.is_successful ? 'Успешно' : 'Неуспешно' }}
        </template>
      </DataTable>
    </v-card>
  </template>
</template>
