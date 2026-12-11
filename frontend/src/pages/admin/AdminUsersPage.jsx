/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useState } from 'react'
import { Edit3, Eye, Filter, RefreshCw, Search, ShieldCheck, UserRound, X } from 'lucide-react'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { adminApi } from '../../services/adminApi'

const roles = [
  ['ADMIN', 'Administrator'],
  ['OPS_MANAGER', 'Operations Manager'],
  ['RESIDENT', 'Resident'],
  ['BUSINESS', 'Business'],
  ['COLLECTOR', 'Collector'],
]
const roleNames = Object.fromEntries(roles)

const displayName = (user) => `${user.first_name || ''} ${user.last_name || ''}`.trim() || 'Unnamed user'
const formatDate = (value) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' }).format(new Date(value)) : '—'

function UserDetails({ user, onClose }) {
  return <section className="panel admin-user-details"><div className="panel-heading"><div><span className="eyebrow">Account details</span><h3>{displayName(user)}</h3></div><button className="icon-button" onClick={onClose} aria-label="Close user details"><X size={18} /></button></div><div className="admin-user-detail-grid"><div><small>Email</small><strong>{user.email}</strong></div><div><small>Phone</small><strong>{user.phone || 'Not provided'}</strong></div><div><small>Roles</small><strong>{user.roles?.length ? user.roles.map((role) => roleNames[role] || role).join(', ') : 'No assigned roles'}</strong></div><div><small>Account status</small><strong>{user.is_active ? 'Active' : 'Inactive'}</strong></div><div><small>Date joined</small><strong>{formatDate(user.date_joined)}</strong></div></div></section>
}

function UserEditor({ user, form, setForm, saving, error, onSave, onCancel }) {
  const toggleRole = (role) => setForm((current) => ({ ...current, roles: current.roles.includes(role) ? current.roles.filter((item) => item !== role) : [...current.roles, role] }))
  return <section className="panel admin-user-editor"><div className="panel-heading"><div><span className="eyebrow">Edit account</span><h3>{displayName(user)}</h3><p>Update the complete role assignment and account status.</p></div><button className="icon-button" onClick={onCancel} aria-label="Close editor"><X size={18} /></button></div>{error && <div className="form-alert" role="alert">{error}</div>}<fieldset disabled={saving} className="admin-role-fieldset"><legend>Roles</legend><div className="admin-role-options">{roles.map(([value, label]) => <label className="check-field" key={value}><input type="checkbox" checked={form.roles.includes(value)} onChange={() => toggleRole(value)} /> {label}</label>)}</div></fieldset><label className="check-field admin-active-field"><input type="checkbox" checked={form.is_active} onChange={(event) => setForm((current) => ({ ...current, is_active: event.target.checked }))} disabled={saving} /> Active account</label><div className="form-actions resource-actions"><button className="outline-button" type="button" onClick={onCancel} disabled={saving}>Cancel</button><button className="button" type="button" onClick={onSave} disabled={saving}>{saving ? 'Saving…' : 'Save changes'}</button></div></section>
}

export default function AdminUsersPage() {
  const [data, setData] = useState({ results: [], count: 0, next: null, previous: null })
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [feedback, setFeedback] = useState('')
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [role, setRole] = useState('')
  const [active, setActive] = useState('')
  const [page, setPage] = useState(1)
  const [viewed, setViewed] = useState(null)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState({ roles: [], is_active: true })
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)

  const load = useCallback(async () => {
    setState('loading'); setError('')
    try {
      const params = { page }
      if (search) params.search = search
      if (role) params.role = role
      if (active) params.is_active = active
      setData(await adminApi.getUsers(params)); setState('ready')
    } catch (requestError) { setError(getApiError(requestError, 'Users could not be loaded.')); setState('error') }
  }, [active, page, role, search])

  useEffect(() => { load() }, [load])

  const submitSearch = (event) => { event.preventDefault(); setPage(1); setSearch(searchInput.trim()) }
  const changeFilter = (setter) => (event) => { setter(event.target.value); setPage(1) }
  const openDetails = async (user) => {
    setError('')
    try { const details = await adminApi.getUser(user.id); setViewed(details); setError('') } catch (requestError) { setError(getApiError(requestError, 'User details could not be loaded.')); setState('ready') }
  }
  const openEditor = (user) => { setForm({ roles: [...(user.roles || [])], is_active: Boolean(user.is_active) }); setFormError(''); setEditing(user) }
  const save = async () => {
    const removingAdmin = editing.roles?.includes('ADMIN') && !form.roles.includes('ADMIN')
    const deactivating = editing.is_active && !form.is_active
    const confirmationDetails = [removingAdmin && 'Administrator access will be removed.', deactivating && 'The account will be deactivated.'].filter(Boolean).join(' ')
    if (confirmationDetails && !window.confirm(`Update ${displayName(editing)}? ${confirmationDetails}`)) return
    setSaving(true); setFormError(''); setFeedback('')
    try {
      const updated = await adminApi.updateUser(editing.id, form)
      setEditing(null); setViewed(updated); setFeedback('User account updated.'); await load()
    } catch (requestError) { setFormError(getApiError(requestError, 'The user account could not be updated.')) } finally { setSaving(false) }
  }

  return <div className="admin-page"><div className="page-title-row"><div><span className="eyebrow">Access administration</span><h2>User management</h2><p className="page-subtitle">Review accounts and keep CleanCity access aligned with each team member’s responsibilities.</p></div><button className="refresh-button" onClick={load} disabled={state === 'loading'}><RefreshCw size={15} /> Refresh</button></div>{feedback && <div className="form-success" role="status">{feedback}</div>}{viewed && !editing && <UserDetails user={viewed} onClose={() => setViewed(null)} />}{editing && <UserEditor user={editing} form={form} setForm={setForm} saving={saving} error={formError} onSave={save} onCancel={() => setEditing(null)} />}<form className="admin-users-toolbar" onSubmit={submitSearch}><label className="search-field"><Search size={16} /><input value={searchInput} onChange={(event) => setSearchInput(event.target.value)} placeholder="Search name, email or phone…" aria-label="Search users" /></label><label className="filter-field"><Filter size={15} /><span>Role</span><select value={role} onChange={changeFilter(setRole)} aria-label="Filter by role"><option value="">All roles</option>{roles.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></label><label className="filter-field"><span>Status</span><select value={active} onChange={changeFilter(setActive)} aria-label="Filter by account status"><option value="">All accounts</option><option value="true">Active</option><option value="false">Inactive</option></select></label><button className="button" type="submit">Search</button></form>{error && state === 'ready' && <div className="form-alert" role="alert">{error}</div>}{state === 'loading' && <LoadingState label="Loading user accounts…" />}{state === 'error' && <ErrorState message={error} onRetry={load} />}{state === 'ready' && !data.results?.length && <EmptyState title="No matching users" text={search || role || active ? 'Try changing the search or filters.' : 'User accounts will appear here when available.'} />}{state === 'ready' && data.results?.length > 0 && <><div className="admin-users-table-wrap"><table className="admin-users-table"><thead><tr><th>Name</th><th>Contact</th><th>Roles</th><th>Status</th><th>Date joined</th><th><span className="sr-only">Actions</span></th></tr></thead><tbody>{data.results.map((user) => { const protectedAccount = !user.roles?.length; return <tr key={user.id}><td><div className="admin-user-name"><span className="admin-user-avatar"><UserRound size={15} /></span><strong>{displayName(user)}</strong></div></td><td><span className="admin-user-contact">{user.email}<small>{user.phone || 'No phone provided'}</small></span></td><td><div className="user-roles">{user.roles?.length ? user.roles.map((item) => <span className="role-badge" key={item}>{roleNames[item] || item}</span>) : <span className="admin-user-muted">No roles</span>}</div></td><td><span className={user.is_active ? 'active-badge' : 'inactive-badge'}>{user.is_active ? 'Active' : 'Inactive'}</span></td><td>{formatDate(user.date_joined)}</td><td><div className="admin-user-actions"><button className="icon-button" onClick={() => openDetails(user)} aria-label={`View ${displayName(user)}`}><Eye size={16} /></button>{protectedAccount ? <span className="admin-protected-account"><ShieldCheck size={14} /> Protected</span> : <button className="icon-button" onClick={() => openEditor(user)} disabled={saving} aria-label={`Edit ${displayName(user)}`}><Edit3 size={16} /></button>}</div></td></tr> })}</tbody></table></div><div className="admin-users-pagination"><span>Showing {data.results.length} of {data.count} accounts</span><div><button className="outline-button" onClick={() => setPage((current) => current - 1)} disabled={!data.previous || state === 'loading'}>Previous</button><span>Page {page}</span><button className="outline-button" onClick={() => setPage((current) => current + 1)} disabled={!data.next || state === 'loading'}>Next</button></div></div></>}</div>
}
