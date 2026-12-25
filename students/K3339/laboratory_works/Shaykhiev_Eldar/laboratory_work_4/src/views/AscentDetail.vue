<script setup>
import { ref } from 'vue'
import { api, session } from '../api'
import { ascentColor, ascentStatus } from '../ascents'
import { climberName } from '../catalogs'
import { useLoad } from '../useLoad'
import CompletionForm from '../components/CompletionForm.vue'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'

const props = defineProps({ id: { type: String, required: true } })
const ascent = ref(null)
const editing = ref(false)
const notice = ref('')
const participantColumns = [['climber', 'Альпинист'], ['role', 'Роль'], ['outcome_display', 'Итог'], ['incident', 'Что случилось']]
const dates = [
  ['planned_start', 'Плановое начало'], ['planned_end', 'Плановое завершение'],
  ['actual_start', 'Фактическое начало'], ['actual_end', 'Фактическое завершение'],
]

const { loading, error, load } = useLoad(async () => {
  const { data } = await api.get('/api/ascents/' + props.id + '/')
  ascent.value = data
})

function saved(record) {
  ascent.value = record
  editing.value = false
  notice.value = 'Итоги восхождения сохранены.'
}
</script>

<template>
  <RouterLink class="back-link" to="/ascents">Восхождения</RouterLink>
  <div class="page-heading">
    <div>
      <h1>{{ ascent?.title || 'Карточка восхождения' }}</h1>
      <v-chip v-if="ascent" class="mt-2" size="small" :color="ascentColor(ascent)">{{ ascentStatus(ascent) }}</v-chip>
    </div>
    <v-btn v-if="ascent && session.user?.is_staff" color="primary" @click="editing = true">
      {{ ascent.actual_end ? 'Исправить итоги' : 'Завершить восхождение' }}
    </v-btn>
  </div>
  <v-alert v-if="notice" type="success" variant="tonal" class="mb-4" role="status">{{ notice }}</v-alert>
  <LoadState :loading="loading" :error="error" @retry="load">
    <template v-if="ascent">
      <v-card class="panel panel-body">
        <h2>График восхождения</h2>
        <dl class="facts">
          <div><dt>Отделение</dt><dd>{{ ascent.section_name }}</dd></div>
          <div><dt>Вершина</dt><dd><RouterLink :to="'/mountains/' + ascent.route.mountain.id">{{ ascent.route.mountain.name }}</RouterLink></dd></div>
          <div><dt>Маршрут</dt><dd><RouterLink :to="'/routes/' + ascent.route.id">{{ ascent.route.name }}</RouterLink></dd></div>
          <div v-for="[key, label] in dates" :key="key"><dt>{{ label }}</dt><dd>{{ ascent[key] ?? '—' }}</dd></div>
        </dl>
        <div v-if="ascent.report" class="details-section">
          <h3>Пояснение об отделении</h3>
          <p class="error-text">{{ ascent.report }}</p>
        </div>
      </v-card>
      <v-card class="panel">
        <h2 class="panel-body mb-0">Участники восхождения</h2>
        <DataTable :columns="participantColumns" :rows="ascent.participants" caption="Участники восхождения">
          <template #cell-climber="{ row }"><RouterLink :to="'/climbers/' + row.climber.id">{{ climberName(row.climber) }}</RouterLink></template>
          <template #cell-role="{ row }">{{ row.is_leader ? 'Руководитель' : 'Участник' }}</template>
          <template #cell-incident="{ row }">{{ row.incident || '—' }}</template>
        </DataTable>
      </v-card>
    </template>
  </LoadState>
  <v-dialog v-model="editing" max-width="760" scrollable persistent aria-label="Итоги восхождения">
    <CompletionForm v-if="editing" :ascent="ascent" @saved="saved" @close="editing = false" />
  </v-dialog>
</template>
