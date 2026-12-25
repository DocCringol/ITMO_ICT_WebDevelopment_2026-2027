<script setup>
defineProps({ mountains: { type: Array, required: true } })
</script>

<template>
  <ul>
    <li v-for="mountain in mountains" :key="mountain.id">
      {{ mountain.name }} · {{ mountain.height }} м · {{ mountain.country }}, {{ mountain.region }}
    </li>
  </ul>
  <p v-if="!mountains.length">Вершин пока нет.</p>
</template>
