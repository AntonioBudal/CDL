import { computed, ref } from 'vue'
import { api, ApiError } from '../services/api.ts'
import { clearNoteDrafts } from '../utils/readingNoteDraft.ts'

import type { AuthConfigResponse, SessionItem, UserRead } from '../types.ts'

const currentUser = ref<UserRead | null>(null)
const currentSessionId = ref<string | null>(null)
const ownerSetupRequired = ref<boolean>(false)
const allowRegistration = ref<boolean>(true)
const googleAuthEnabled = ref<boolean>(false)
const googleClientId = ref<string | null>(null)
const isInitialized = ref<boolean>(false)
const isLoading = ref<boolean>(false)
const authError = ref<string | null>(null)

export function useAuthStore() {
  const user = computed(() => currentUser.value)
  const isAuthenticated = computed(() => currentUser.value !== null)
  const isAdmin = computed(() => currentUser.value?.role === 'admin')

  async function checkAuth(force: boolean = false): Promise<boolean> {
    if (isInitialized.value && !force) {
      return isAuthenticated.value
    }
    isLoading.value = true
    try {
      // 1. Carrega configuração pública do servidor
      try {
        const config: AuthConfigResponse = await api.getAuthConfig()
        ownerSetupRequired.value = config.owner_setup_required
        allowRegistration.value = config.allow_registration
        googleAuthEnabled.value = Boolean(config.google_auth_enabled)
        googleClientId.value = config.google_client_id ?? null
      } catch {
        // Fallback defensivo caso o endpoint não responda
        ownerSetupRequired.value = false
        allowRegistration.value = true
        googleAuthEnabled.value = false
        googleClientId.value = null
      }

      // 2. Consulta usuário autenticado via cookie de sessão
      const user = await api.getMe()
      currentUser.value = user
      isInitialized.value = true
      return true
    } catch (err) {
      currentUser.value = null
      isInitialized.value = true
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function login(usernameOrEmail: string, password: string): Promise<UserRead> {
    isLoading.value = true
    authError.value = null
    try {
      const response = await api.login(usernameOrEmail, password)
      currentUser.value = response.user
      currentSessionId.value = response.session_id
      ownerSetupRequired.value = false
      isInitialized.value = true
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('caderno_auth_changed'))
      }
      return response.user
    } catch (err: unknown) {
      if (err instanceof ApiError && err.status === 429) {
        const detail = (err.data as { detail?: string })?.detail
        authError.value = detail || 'Limite de tentativas atingido. Por favor, aguarde alguns instantes antes de tentar novamente.'
      }
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function setupOwner(password: string): Promise<UserRead> {
    isLoading.value = true
    try {
      const response = await api.setupOwner(password)
      currentUser.value = response.user
      currentSessionId.value = response.session_id
      ownerSetupRequired.value = false
      isInitialized.value = true
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('caderno_auth_changed'))
      }
      return response.user
    } finally {
      isLoading.value = false
    }
  }

  async function register(payload: {
    username: string
    display_name: string
    email?: string | null
    password: string
  }): Promise<UserRead> {
    isLoading.value = true
    try {
      const response = await api.register(payload)
      currentUser.value = response.user
      currentSessionId.value = response.session_id
      isInitialized.value = true
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('caderno_auth_changed'))
      }
      return response.user
    } finally {
      isLoading.value = false
    }
  }

  async function logout(): Promise<void> {
    try {
      await api.logout()
    } catch {
      // Ignora erro de rede no logout
    } finally {
      clearNoteDrafts()
      currentUser.value = null
      currentSessionId.value = null
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('caderno_auth_changed'))
      }
    }
  }

  async function fetchSessions(): Promise<SessionItem[]> {
    return await api.getSessions()
  }

  async function revokeSession(sessionId: string): Promise<void> {
    await api.revokeSession(sessionId)
  }

  async function logoutAll(): Promise<number> {
    const res = await api.logoutAll()
    return res.revoked_count
  }

  async function loginWithGoogle(credential: string): Promise<UserRead> {
    isLoading.value = true
    try {
      const response = await api.loginWithGoogle(credential)
      currentUser.value = response.user
      currentSessionId.value = response.session_id
      ownerSetupRequired.value = false
      isInitialized.value = true
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('caderno_auth_changed'))
      }
      return response.user
    } finally {
      isLoading.value = false
    }
  }

  async function linkGoogle(credential: string): Promise<void> {
    await api.linkGoogle(credential)
    const updated = await api.getMe()
    currentUser.value = updated
  }

  async function unlinkGoogle(): Promise<void> {
    await api.unlinkGoogle()
    const updated = await api.getMe()
    currentUser.value = updated
  }

  return {
    currentUser,
    user,
    currentSessionId,
    ownerSetupRequired,
    allowRegistration,
    googleAuthEnabled,
    googleClientId,
    isInitialized,
    isLoading,
    authError,
    isAuthenticated,
    isAdmin,
    checkAuth,
    login,
    loginWithGoogle,
    linkGoogle,
    unlinkGoogle,
    setupOwner,
    register,
    logout,
    fetchSessions,
    revokeSession,
    logoutAll,
  }
}

