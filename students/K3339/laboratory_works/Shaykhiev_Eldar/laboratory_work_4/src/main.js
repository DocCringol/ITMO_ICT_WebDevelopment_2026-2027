import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import {
  VAlert, VApp, VBtn, VCard, VChip, VDialog, VMain, VProgressLinear, VSelect,
  VTable, VTextarea, VTextField,
} from 'vuetify/components'
import { Ripple } from 'vuetify/directives'
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg'
import 'vuetify/styles'
import './style.css'
import App from './App.vue'
import { errorText, loadProfile, session } from './api'
import AuthView from './views/AuthView.vue'
import ProfileView from './views/ProfileView.vue'
import CatalogView from './views/CatalogView.vue'
import CatalogDetail from './views/CatalogDetail.vue'
import AscentsView from './views/AscentsView.vue'
import AscentDetail from './views/AscentDetail.vue'
import SectionsView from './views/SectionsView.vue'
import ReportsView from './views/ReportsView.vue'

const router = createRouter({
  history: createWebHashHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: '/', redirect: '/ascents' },
    { path: '/login', name: 'login', component: AuthView, meta: { guest: true } },
    { path: '/register', name: 'register', component: AuthView, props: { register: true }, meta: { guest: true } },
    { path: '/profile', component: ProfileView },
    { path: '/ascents', component: AscentsView },
    { path: '/sections', component: SectionsView },
    { path: '/ascents/:id(\\d+)', component: AscentDetail, props: true },
    { path: '/reports', component: ReportsView },
    { path: '/:resource(clubs|climbers|mountains|routes)', component: CatalogView, props: true },
    { path: '/:resource(clubs|climbers|mountains|routes)/:id(\\d+)', component: CatalogDetail, props: true },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

// Восстановление профиля заканчивается до первого решения роутера о доступе к странице.
if (session.token) {
  try {
    await loadProfile()
  } catch (error) {
    if (session.token) session.message = errorText(error)
  }
}

router.beforeEach((to) => {
  if (!to.meta.guest && !session.user) return { name: 'login', query: { next: to.fullPath } }
  if (to.meta.guest && session.user) return '/ascents'
})

const vuetify = createVuetify({
  components: {
    VAlert, VApp, VBtn, VCard, VChip, VDialog, VMain, VProgressLinear, VSelect,
    VTable, VTextarea, VTextField,
  },
  directives: { Ripple },
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
  theme: {
    defaultTheme: 'club',
    themes: {
      club: {
        dark: false,
        colors: {
          primary: '#20584c',
          secondary: '#376b81',
          background: '#f1f5f3',
          surface: '#ffffff',
          success: '#246747',
          error: '#a63330',
        },
      },
    },
  },
  defaults: {
    VBtn: { rounded: 'lg', elevation: 0, ripple: false },
    VTextField: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VTextarea: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VSelect: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VCard: { elevation: 0 },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
