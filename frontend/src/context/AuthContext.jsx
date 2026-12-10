import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { authApi, tokenStore } from '../services/api'
const AuthContext = createContext(null)
export function AuthProvider({ children }) { const [user, setUser] = useState(null); const [loading, setLoading] = useState(Boolean(tokenStore.getAccess())); const loadUser = useCallback(async () => { try { const { data } = await authApi.me(); setUser(data) } catch { tokenStore.clear(); setUser(null) } finally { setLoading(false) } }, []);
  // The initial request synchronizes persisted authentication with the backend.
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { if (tokenStore.getAccess()) loadUser() }, [loadUser]); const login = useCallback(async (credentials) => { const { data } = await authApi.login(credentials); tokenStore.set(data); const current = await authApi.me(); setUser(current.data); return current.data }, []); const register = useCallback(async (payload) => { const { data } = await authApi.register(payload); return data }, []); const logout = useCallback(async () => { const refresh = localStorage.getItem('cleancity_refresh_token'); try { if (refresh) await authApi.logout(refresh) } finally { tokenStore.clear(); setUser(null) } }, []); const value = useMemo(() => ({ user, loading, isAuthenticated: Boolean(user), login, register, logout, refreshUser: loadUser }), [user, loading, login, register, logout, loadUser]); return <AuthContext.Provider value={value}>{children}</AuthContext.Provider> }
// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => useContext(AuthContext)
