import { api } from './api'
import { unwrapList } from './portalApi'

export const adminApi = {
  getCategories: async () => unwrapList((await api.get('/waste-categories/')).data),
  getServices: async () => unwrapList((await api.get('/services/')).data),
  getServiceAreas: async () => unwrapList((await api.get('/service-areas/')).data),
  createServiceArea: async (payload) => (await api.post('/service-areas/', payload)).data,
  updateServiceArea: async (id, payload) => (await api.patch(`/service-areas/${id}/`, payload)).data,
  getInvoices: async () => unwrapList((await api.get('/invoices/')).data),
  getPayments: async () => unwrapList((await api.get('/payments/')).data),
  getUsers: async (params = {}) => (await api.get('/users/', { params })).data,
  getUser: async (id) => (await api.get(`/users/${id}/`)).data,
  updateUser: async (id, payload) => (await api.patch(`/users/${id}/`, payload)).data,
  inviteStaff: async (payload) => (await api.post('/auth/staff-invitations/', payload)).data,
}
