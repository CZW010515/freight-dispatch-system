import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'Login', component: () => import('../views/LoginView.vue'), meta: { guest: true } },
    {
      path: '/',
      component: () => import('../layouts/MainLayout.vue'),
      meta: { auth: true },
      children: [
        { path: '', redirect: '/dashboard' },
        { path: 'dashboard', name: 'Dashboard', component: () => import('../views/DashboardView.vue') },
        { path: 'orders', name: 'Orders', component: () => import('../views/OrdersView.vue'), meta: { roles: ['admin', 'dispatcher'] } },
        { path: 'orders/:id', name: 'OrderDetail', component: () => import('../views/OrderDetailView.vue'), meta: { roles: ['admin', 'dispatcher'] } },
        { path: 'routes', name: 'Routes', component: () => import('../views/RoutesView.vue'), meta: { roles: ['admin', 'dispatcher'] } },
        { path: 'location', name: 'Location', component: () => import('../views/LocationView.vue'), meta: { roles: ['admin', 'dispatcher'] } },
        { path: 'dispatch-records', name: 'DispatchRecords', component: () => import('../views/DispatchRecordsView.vue'), meta: { roles: ['admin', 'dispatcher'] } },
        { path: 'security-events', name: 'SecurityEvents', component: () => import('../views/SecurityEventsView.vue'), meta: { roles: ['admin', 'dispatcher'] } },
        { path: 'driver', name: 'Driver', component: () => import('../views/DriverView.vue'), meta: { roles: ['driver'] } },
      ],
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const auth = useAuthStore()
  if (to.meta.auth && !auth.isLoggedIn) return next('/login')
  if (to.meta.guest && auth.isLoggedIn) return next('/')
  const roles = to.meta.roles as string[] | undefined
  if (roles && auth.user && !roles.includes(auth.user.role)) return next('/dashboard')
  next()
})

export default router
