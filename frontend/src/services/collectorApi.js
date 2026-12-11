import { api } from './api'
import { unwrapList } from './portalApi'

export const collectorApi = {
  getCollectors: async () => unwrapList((await api.get('/collectors/')).data),
  getAllCollectors: async () => {
    const collectors = []
    let next = '/collectors/'
    while (next) {
      const data = (await api.get(next)).data
      if (Array.isArray(data)) return collectors.concat(data)
      collectors.push(...(data?.results || []))
      next = data?.next || null
    }
    return collectors
  },
  getCollector: async (id) => (await api.get(`/collectors/${id}/`)).data,
  createCollector: async (payload) => (await api.post('/collectors/', payload)).data,
  updateCollector: async (id, payload) => (await api.patch(`/collectors/${id}/`, payload)).data,
  getAssignments: async () => unwrapList((await api.get('/collector/assignments/')).data),
  getAssignment: async (id) => (await api.get(`/collector/assignments/${id}/`)).data,
  startAssignment: async (id) => (await api.post(`/collector/assignments/${id}/start/`)).data,
  completeAssignment: async (id) => (await api.post(`/collector/assignments/${id}/complete/`)).data,
}
