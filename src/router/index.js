import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Recommendation from '../views/Recommendation.vue'
import Purchase from '../views/Purchase.vue'


const router = createRouter({

  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [

    {
      path: '/',
      name: 'login',
      component: Login
    },

    {
      path: '/login',
      name: 'login-page',
      component: Login
    },

    {
      path: '/register',
      name: 'register',
      component: Register
    },

    {
      path: '/recommend',
      name: 'recommend',
      component: Recommendation
    },

    {
      path: '/purchase',
      name: 'purchase',
      component: Purchase
    }

  ],

})


export default router