import api from './api'

export const complaintService = {
  list: (params) => api.get('/complaints', { params }),
  create: (payload) => api.post('/complaints', payload),
  get: (id) => api.get(`/complaints/${id}`),
  history: (id) => api.get(`/complaints/${id}/history`),
  reopen: (id, payload) => api.post(`/complaints/${id}/reopen`, payload),
  attachments: (id, formData) => api.post(`/complaints/${id}/attachments`, formData),
  aiAnalysis: (id) => api.get(`/complaints/${id}/ai-analysis`),
}
