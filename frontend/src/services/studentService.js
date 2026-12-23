import api from './api'

export const studentService = {
  profile: () => api.get('/students/profile'),
  updateProfile: (payload) => api.patch('/students/profile', payload),
  complaints: () => api.get('/students/complaints'),
  dashboard: () => api.get('/students/dashboard'),
  notifications: () => api.get('/students/notifications'),
  feedback: (id, payload) => api.post(`/students/complaints/${id}/feedback`, payload),
  confirmResolution: (id) => api.post(`/students/complaints/${id}/confirm-resolution`),
}
