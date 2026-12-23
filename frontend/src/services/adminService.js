import api from './api'

export const adminService = {
  dashboard: () => api.get('/admin/dashboard'),
  complaints: (params) => api.get('/admin/complaints', { params }),
  users: (params) => api.get('/admin/users', { params }),
  updateUserStatus: (id, payload) => api.patch(`/admin/users/${id}/status`, payload),
  createStaff: (payload) => api.post('/admin/staff', payload),
  departments: () => api.get('/admin/departments'),
  createDepartment: (payload) => api.post('/admin/departments', payload),
  updateDepartment: (id, payload) => api.patch(`/admin/departments/${id}`, payload),
  assign: (id, payload) => api.post(`/admin/complaints/${id}/assign`, payload),
  reassign: (id, payload) => api.post(`/admin/complaints/${id}/reassign`, payload),
  escalations: () => api.get('/admin/escalations'),
  resolveEscalation: (id) => api.post(`/admin/escalations/${id}/resolve`),
  analytics: () => api.get('/admin/analytics'),
  heatmap: () => api.get('/admin/heatmap'),
}
