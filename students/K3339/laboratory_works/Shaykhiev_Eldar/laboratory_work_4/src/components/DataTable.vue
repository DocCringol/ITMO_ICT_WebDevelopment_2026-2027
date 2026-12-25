<script setup>
defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, required: true },
  caption: { type: String, required: true },
  empty: { type: String, default: 'Записей пока нет.' },
})
</script>

<template>
  <v-table class="data-table">
    <caption class="screen-reader-only">{{ caption }}</caption>
    <thead>
      <tr><th v-for="[key, label] in columns" :key="key" scope="col">{{ label }}</th></tr>
    </thead>
    <tbody>
      <tr v-for="(row, index) in rows" :key="row.id ?? index">
        <td v-for="[key] in columns" :key="key">
          <slot :name="'cell-' + key" :row="row">{{ row[key] ?? '—' }}</slot>
        </td>
      </tr>
      <tr v-if="!rows.length"><td :colspan="columns.length" class="muted">{{ empty }}</td></tr>
    </tbody>
  </v-table>
</template>
