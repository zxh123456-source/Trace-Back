import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const STORAGE_KEY = 'traceback_user'

export const useUserStore = defineStore('user', () => {
  // 用户信息
  const userInfo = ref(null)
  const token = ref(null)
  const isLoggedIn = computed(() => !!token.value)

  // 初始化时从 localStorage 读取
  const initFromStorage = () => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY)
      if (stored) {
        const data = JSON.parse(stored)
        userInfo.value = data.userInfo || null
        token.value = data.token || null
      }
    } catch (e) {
      console.error('Failed to load user from storage:', e)
    }
  }

  // 保存到 localStorage
  const saveToStorage = () => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        userInfo: userInfo.value,
        token: token.value
      }))
    } catch (e) {
      console.error('Failed to save user to storage:', e)
    }
  }

  // 登录
  const login = (userData, userToken) => {
    userInfo.value = userData
    token.value = userToken
    saveToStorage()
  }

  // 登出
  const logout = () => {
    userInfo.value = null
    token.value = null
    localStorage.removeItem(STORAGE_KEY)
  }

  // 更新用户信息
  const updateUserInfo = (newInfo) => {
    if (userInfo.value) {
      userInfo.value = { ...userInfo.value, ...newInfo }
      saveToStorage()
    }
  }

  // 获取用户ID
  const getUserId = () => {
    return userInfo.value?.userId || userInfo.value?.user_id || null
  }

  // 获取用户名
  const getUsername = () => {
    return userInfo.value?.username || userInfo.value?.name || '用户'
  }

  // 获取用户角色
  const getUserRole = () => {
    return userInfo.value?.role || 'user'
  }

  // 是否为管理员
  const isAdmin = computed(() => {
    return getUserRole() === 'admin' || getUserRole() === 'ADMIN'
  })

  // 初始化
  initFromStorage()

  return {
    userInfo,
    token,
    isLoggedIn,
    isAdmin,
    login,
    logout,
    updateUserInfo,
    getUserId,
    getUsername,
    getUserRole
  }
})
