import api from './api'

export const staffService = {
  profile: () => api.get('/staff/profile'),
  assigned: () => api.get('/staff/assigned-complaints'),
  accept: (id) => api.post(`/staff/complaints/${id}/accept`),
  reject: (id, payload) => api.post(`/staff/complaints/${id}/reject`, payload),
  updateStatus: (id, payload) => api.patch(`/staff/complaints/${id}/status`, payload),
  resolution: (id, payload) => api.post(`/staff/complaints/${id}/resolution`, payload),
  proof: (id, formData) => api.post(`/staff/complaints/${id}/proof`, formData),
}
