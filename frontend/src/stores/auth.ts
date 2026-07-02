import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { UserBrief } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const user = ref<UserBrief | null>(
    JSON.parse(localStorage.getItem('user') || 'null')
  )

  const isLoggedIn = ref(!!token.value)
  const isAdmin = ref(user.value?.role === 'admin')

  function setAuth(t: string, u: UserBrief) {
    token.value = t
    user.value = u
    isLoggedIn.value = true
    isAdmin.value = u.role === 'admin'
    localStorage.setItem('token', t)
    localStorage.setItem('user', JSON.stringify(u))
  }

  function logout() {
    token.value = null
    user.value = null
    isLoggedIn.value = false
    isAdmin.value = false
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return { token, user, isLoggedIn, isAdmin, setAuth, logout }
})
