import { api } from './api'
import { unwrapList } from './portalApi'

export const operationsApi = {
  getRequests: async () => unwrapList((await api.get('/collection-requests/')).data),
  transitionRequest: async (id, status) => (await api.post(`/collection-requests/${id}/transition/`, { status })).data,
  getTeams: async () => unwrapList((await api.get('/teams/')).data),
  createTeam: async (payload) => (await api.post('/teams/', payload)).data,
  updateTeam: async (id, payload) => (await api.patch(`/teams/${id}/`, payload)).data,
  getVehicles: async () => unwrapList((await api.get('/vehicles/')).data),
  createVehicle: async (payload) => (await api.post('/vehicles/', payload)).data,
  updateVehicle: async (id, payload) => (await api.patch(`/vehicles/${id}/`, payload)).data,
  getAssignments: async () => unwrapList((await api.get('/assignments/')).data),
  createAssignment: async (payload) => (await api.post('/assignments/', payload)).data,
  getSummary: async () => (await api.get('/analytics/summary/')).data,
}
