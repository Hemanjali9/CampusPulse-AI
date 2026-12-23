import axios from 'axios'

export const tokenService = {
  getAccess: () => localStorage.getItem('campuspulse_access'),
  getRefresh: () => localStorage.getItem('campuspulse_refresh'),
  setSession: ({ accessToken, refreshToken }) => {
    if (accessToken) localStorage.setItem('campuspulse_access', accessToken)
    if (refreshToken) localStorage.setItem('campuspulse_refresh', refreshToken)
  },
  clear: () => {
    localStorage.removeItem('campuspulse_access')
    localStorage.removeItem('campuspulse_refresh')
    localStorage.removeItem('campuspulse_user')
  },
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api',
  timeout: 15000,
})

let refreshPromise = null

api.interceptors.request.use((config) => {
  const token = tokenService.getAccess()
  if (token && !config.headers.Authorization) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

const isAuthEndpoint = (url = '') =>
  /\/auth\/(login|google|register|refresh|logout)(?:\?|$)/.test(url)

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    const status = error.response?.status
    const errorCode = error.response?.data?.error?.code
    const tokenFailure = status === 401 || errorCode === 'INVALID_TOKEN'
    if (
      tokenFailure &&
      original &&
      !original._retry &&
      !isAuthEndpoint(original.url) &&
      tokenService.getRefresh()
    ) {
      original._retry = true
      try {
        if (!refreshPromise) {
          refreshPromise = api.post('/auth/refresh', {}, {
            headers: { Authorization: `Bearer ${tokenService.getRefresh()}` },
          }).finally(() => {
            refreshPromise = null
          })
        }
        const response = await refreshPromise
        const accessToken = response.data?.data?.access_token
        if (!accessToken) throw new Error('Refresh response did not contain an access token')
        tokenService.setSession({ accessToken })
        original.headers.Authorization = `Bearer ${tokenService.getAccess()}`
        return api(original)
      } catch {
        tokenService.clear()
        window.dispatchEvent(new CustomEvent('campuspulse:session-expired'))
        if (!window.location.pathname.includes('/login')) window.location.assign('/login')
      }
    }
    return Promise.reject(error)
  },
)

export const apiErrorMessage = (error) =>
  error.response?.data?.message ||
  (error.code === 'ERR_NETWORK'
    ? 'CampusPulse could not reach the backend.'
    : 'An unexpected request error occurred.')

export default api
