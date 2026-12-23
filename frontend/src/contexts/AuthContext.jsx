import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { authService } from '../services/authService'
import { tokenService } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const isMock = import.meta.env.VITE_USE_MOCK_DATA === 'true'
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    let active = true
    const restoreSession = async () => {
      if (isMock) {
        try {
          if (active) setUser(JSON.parse(localStorage.getItem('campuspulse_user')))
        } catch {
          localStorage.removeItem('campuspulse_user')
        } finally {
          if (active) setReady(true)
        }
        return
      }

      if (!tokenService.getAccess() || !tokenService.getRefresh()) {
        tokenService.clear()
        if (active) setReady(true)
        return
      }

      try {
        const response = await authService.me()
        const authenticatedUser = response.data.data.user
        if (active) {
          localStorage.setItem('campuspulse_user', JSON.stringify(authenticatedUser))
          setUser(authenticatedUser)
        }
      } catch {
        tokenService.clear()
        if (active) setUser(null)
      } finally {
        if (active) setReady(true)
      }
    }

    restoreSession()
    return () => { active = false }
  }, [isMock])

  useEffect(() => {
    const handleExpired = () => {
      setUser(null)
      setReady(true)
    }
    window.addEventListener('campuspulse:session-expired', handleExpired)
    return () => window.removeEventListener('campuspulse:session-expired', handleExpired)
  }, [])

  const saveSession = useCallback((data) => {
    tokenService.setSession({
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
    })
    localStorage.setItem('campuspulse_user', JSON.stringify(data.user))
    setUser(data.user)
    setReady(true)
    return data.user
  }, [])

  const login = useCallback(async (credentials, portal = 'STUDENT') => {
    if (isMock) {
      const email = credentials.email.toLowerCase()
      const role = portal
      const mockUser = {
        id: `${role}-demo`,
        full_name: role === 'ADMIN' ? 'Aarav Admin'
          : role === 'STAFF' ? 'Sara Staff'
          : 'Jenna Student',
        email,
        role,
        status: 'ACTIVE',
        department: 'Computer Science',
      }
      localStorage.setItem('campuspulse_user', JSON.stringify(mockUser))
      setUser(mockUser)
      return mockUser
    }

    const response = await authService.login(credentials)
    return saveSession(response.data.data)
  }, [isMock, saveSession])

  const googleLogin = useCallback(async (credential) => {
    const response = await authService.googleLogin(credential)
    return saveSession(response.data.data)
  }, [saveSession])

  const register = useCallback(async (payload) => {
    if (isMock) {
      const mockUser = { ...payload, id: 'STUDENT-demo', role: 'STUDENT', status: 'ACTIVE' }
      localStorage.setItem('campuspulse_user', JSON.stringify(mockUser))
      setUser(mockUser)
      return mockUser
    }
    return authService.register(payload)
  }, [isMock])

  const logout = useCallback(async () => {
    if (!isMock) {
      try {
        await authService.logout()
      } catch {
        // Local session cleanup remains the fallback.
      }
    }
    tokenService.clear()
    setUser(null)
  }, [isMock])

  const value = useMemo(() => ({
    user,
    isAuthenticated: Boolean(user),
    ready,
    isMock,
    login,
    googleLogin,
    register,
    logout,
  }), [user, ready, isMock, login, googleLogin, register, logout])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
