import api from './api'
import { tokenService } from './api'

export const authService = {
  login: (payload) => api.post('/auth/login', payload),
  googleLogin: (credential) => api.post('/auth/google', { credential }),
  register: (payload) => api.post('/auth/register', payload),
  me: () => api.get('/auth/me'),
  logout: () =>
    api.post('/auth/logout', {}, {
      headers: { Authorization: `Bearer ${tokenService.getRefresh()}` },
    }),
  changePassword: (payload) => api.post('/auth/change-password', payload),
}
