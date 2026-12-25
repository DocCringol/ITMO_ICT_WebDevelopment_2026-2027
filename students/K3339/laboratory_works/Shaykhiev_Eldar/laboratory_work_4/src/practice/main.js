import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import PracticeApp from './PracticeApp.vue'
import Hello from './Hello.vue'
import Mountains from './Mountains.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/hi' },
    { path: '/hi', component: Hello },
    { path: '/mountains', component: Mountains },
  ],
})

createApp(PracticeApp).use(router).mount('#app')
