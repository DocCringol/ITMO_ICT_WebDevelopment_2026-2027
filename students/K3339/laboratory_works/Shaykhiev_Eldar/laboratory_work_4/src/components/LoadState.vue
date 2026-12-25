<script setup>
defineProps({ loading: Boolean, error: String })
defineEmits(['retry'])
</script>

<template>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка данных" />
  <v-alert v-else-if="error" type="error" variant="tonal" role="alert">
    {{ error }}
    <template #append><v-btn variant="text" @click="$emit('retry')">Повторить</v-btn></template>
  </v-alert>
  <slot v-else />
</template>
