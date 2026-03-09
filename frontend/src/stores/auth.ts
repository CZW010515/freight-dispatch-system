import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin } from '../api/auth'
import type { LoginRes } from '../api/auth'

export const useAuthStore = defineStore('auth', () => {
  const access = ref<string | null>(localStorage.getItem('access'))
  const refresh = ref<string | null>(localStorage.getItem('refresh'))
  let initUser: LoginRes['user'] | null = null
  try {
    const s = localStorage.getItem('user')
    initUser = s ? JSON.parse(s) : null
  } catch {}
  const user = ref<LoginRes['user'] | null>(initUser)

  const isLoggedIn = computed(() => !!access.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isDispatcher = computed(() => user.value?.role === 'dispatcher')
  const isDriver = computed(() => user.value?.role === 'driver')

  function setAuth(data: LoginRes) {
    access.value = data.access
    refresh.value = data.refresh
    user.value = data.user
    localStorage.setItem('access', data.access)
    localStorage.setItem('refresh', data.refresh)
    localStorage.setItem('user', JSON.stringify(data.user))
  }

  function logout() {
    access.value = null
    refresh.value = null
    user.value = null
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
    localStorage.removeItem('user')
  }

  async function login(username: string, password: string) {
    const { data } = await apiLogin(username, password)
    setAuth(data)
    return data
  }

  return { access, refresh, user, isLoggedIn, isAdmin, isDispatcher, isDriver, setAuth, logout, login }
})
