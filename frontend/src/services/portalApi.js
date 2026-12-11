import { api } from './api'

const listData = (data) => Array.isArray(data) ? data : data?.results || []
export const unwrapList = listData

export const portalApi = {
  getServices: async () => listData((await api.get('/services/')).data),
  getAddresses: async () => listData((await api.get('/addresses/')).data),
  getServiceAreas: async () => listData((await api.get('/service-areas/')).data),
  createAddress: async (payload) => (await api.post('/addresses/', payload)).data,
  updateAddress: async (id, payload) => (await api.patch(`/addresses/${id}/`, payload)).data,
  deleteAddress: (id) => api.delete(`/addresses/${id}/`),
  getRequests: async () => listData((await api.get('/collection-requests/')).data),
  getRequest: async (id) => (await api.get(`/collection-requests/${id}/`)).data,
  createRequest: async (payload) => (await api.post('/collection-requests/', payload)).data,
  getNotifications: async () => listData((await api.get('/notifications/')).data),
  markNotificationRead: async (id) => (await api.post(`/notifications/${id}/read/`)).data,
  getProfile: async () => (await api.get('/auth/profile/')).data,
  updateProfile: async (payload) => (await api.patch('/auth/profile/', payload)).data,
  updateUser: async (payload) => (await api.patch('/auth/me/', payload)).data,
}
