import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/overview', name: 'Overview', component: () => import('../views/Overview.vue') },
  { path: '/efficiency', name: 'OperationalEfficiency', component: () => import('../views/OperationalEfficiency.vue') },
  { path: '/lines', name: 'Lines', component: () => import('../views/Lines.vue') },
  { path: '/regions', name: 'Regions', component: () => import('../views/Regions.vue') },
  { path: '/forecast', name: 'Forecast', component: () => import('../views/Forecast.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router