<template>
  <main class="practice">
    <nav aria-label="Практика 4.2">
      <RouterLink to="/hi">Первый компонент</RouterLink>
      <RouterLink to="/mountains">Список вершин и форма</RouterLink>
      <a href="./#/">Вернуться в клуб</a>
    </nav>
    <RouterView />
  </main>
</template>

<style>
body {
  margin: 0;
  color: #172b26;
  background: #f1f5f3;
  font: 1rem/1.55 system-ui, sans-serif;
}
.practice {
  width: min(680px, 100% - 32px);
  margin: 26px auto;
}
.practice nav {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 20px;
}
.practice a {
  color: #20584c;
}
.practice form {
  display: grid;
  gap: 10px;
  max-width: 350px;
}
.practice label {
  display: grid;
  gap: 3px;
}
.practice input, .practice button {
  font: inherit;
  padding: 6px 10px;
}
.practice button {
  cursor: pointer;
}
</style>
