import api from './api'

export const departmentService = {
  list: () => api.get('/departments'),
  get: (id) => api.get(`/departments/${id}`),
  complaints: (id) => api.get(`/departments/${id}/complaints`),
}
