import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Analysis from '../views/Analysis.vue'
import Profile from '../views/Profile.vue'
import TestAPI from '../views/TestAPI.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/analyze',
    name: 'Analyze',
    component: Analysis
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile
  },
  {
    path: '/test-api',
    name: 'TestAPI',
    component: TestAPI
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router