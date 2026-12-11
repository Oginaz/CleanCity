/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useRef, useState } from 'react'
import { Edit3, Eye, Filter, Plus, Power, RefreshCw, Search, UserRound, Users, X } from 'lucide-react'
import Button from '../../components/Button'
import FormField from '../../components/FormField'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { adminApi } from '../../services/adminApi'
import { collectorApi } from '../../services/collectorApi'
import { useAuth } from '../../context/AuthContext'

const staffRoles = [
    ['ADMIN', 'Administrators'],
    ['OPS_MANAGER', 'Operations Managers'],
    ['COLLECTOR', 'Collectors'],
]
const roleNames = Object.fromEntries(staffRoles)
const emptyPage = { results: [], count: 0, next: null, previous: null }

const displayName = (user) => `${user.first_name || ''} ${user.last_name || ''}`.trim() || 'Unnamed staff member'
const formatDate = (value) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' }).format(new Date(value)) : '—'
const assignedStaffRoles = (roles = []) => staffRoles.filter(([value]) => roles.includes(value))
const teamLabel = (collector) => {
    if (!collector) return 'Team information unavailable'
    return collector.has_team ? collector.team_names?.join(', ') || 'Assigned team' : 'No team assigned'
}
const blankInvitation = { first_name: '', last_name: '', email: '', phone: '', role: 'COLLECTOR' }

function StaffInvitationForm({ saving, error, onSave, onCancel }) {
    const [form, setForm] = useState(blankInvitation)
    const [validationError, setValidationError] = useState('')

    const update = (event) => {
        setForm((current) => ({ ...current, [event.target.name]: event.target.value }))
        setValidationError('')
    }

    const submit = (event) => {
        event.preventDefault()
        setValidationError('')
        if (!form.first_name.trim() || !form.last_name.trim() || !form.email.trim()) {
            setValidationError('First name, last name and email are required.')
            return
        }
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
            setValidationError('Enter a valid email address.')
            return
        }
        if (!form.role) {
            setValidationError('Select one staff role.')
            return
        }
        onSave({
            first_name: form.first_name.trim(),
            last_name: form.last_name.trim(),
            email: form.email.trim(),
            phone: form.phone.trim(),
            roles: [form.role],
        })
    }

    return <form className="collector-form" onSubmit={submit}>
        {(validationError || error) && <div className="form-alert" role="alert">{validationError || error}</div>}
        <div className="field-row"><FormField label="First name" name="first_name" value={form.first_name} onChange={update} required disabled={saving} /><FormField label="Last name" name="last_name" value={form.last_name} onChange={update} required disabled={saving} /></div>
        <div className="field-row"><FormField label="Email" name="email" type="email" value={form.email} onChange={update} required disabled={saving} /><FormField label="Phone" name="phone" type="tel" value={form.phone} onChange={update} disabled={saving} /></div>
        <fieldset className="admin-role-fieldset" disabled={saving}>
            <legend>Staff role</legend>
            <div className="admin-role-options">
                {staffRoles.map(([value, label]) => <label className="check-field" key={value}><input type="radio" name="role" value={value} checked={form.role === value} onChange={update} /> {label}</label>)}
            </div>
        </fieldset>
        <p className="muted-note">The invited staff member will receive an email with a secure link to set their password.</p>
        <div className="form-actions resource-actions"><button className="outline-button" type="button" onClick={onCancel} disabled={saving}>Cancel</button><Button type="submit" loading={saving}>Send invitation</Button></div>
    </form>
}

function StaffDetails({ user, collector, onClose }) {
    const isCollector = user.roles?.includes('COLLECTOR')
    const displayedRoles = assignedStaffRoles(user.roles).map(([role]) => roleNames[role]).join(', ')
    return <section className="panel admin-user-details">
        <div className="panel-heading">
            <div><span className="eyebrow">Staff details</span><h3>{displayName(user)}</h3></div>
            <button className="icon-button" onClick={onClose} aria-label="Close staff details"><X size={18} /></button>
        </div>
        <div className="admin-user-detail-grid">
            <div><small>Email</small><strong>{user.email}</strong></div>
            <div><small>Phone</small><strong>{user.phone || 'Not provided'}</strong></div>
            <div><small>Staff roles</small><strong>{displayedRoles || 'No assigned roles'}</strong></div>
            <div><small>Account status</small><strong>{user.is_active ? 'Active' : 'Inactive'}</strong></div>
            <div><small>Date joined</small><strong>{formatDate(user.date_joined)}</strong></div>
            {isCollector && <div><small>Team membership</small><strong>{teamLabel(collector)}</strong></div>}
        </div>
    </section>
}

function StaffRoleEditor({ user, canManageAdminRole, saving, error, onSave, onCancel }) {
    const [roles, setRoles] = useState(() => assignedStaffRoles(user.roles).map(([value]) => value))
    const [validationError, setValidationError] = useState('')

    const toggleRole = (role) => {
        if (role === 'ADMIN' && !canManageAdminRole) return
        setValidationError('')
        setRoles((current) => current.includes(role) ? current.filter((value) => value !== role) : [...current, role])
    }

    const save = () => {
        setValidationError('')
        const intendedRoles = roles.filter((role) => staffRoles.some(([value]) => value === role))
        if (intendedRoles.includes('ADMIN') && !canManageAdminRole) {
            setValidationError('Only an active user with the explicit ADMIN role can assign or remove ADMIN.')
            return
        }
        onSave(intendedRoles)
    }

    return <section className="panel resource-editor collector-editor">
        <div className="panel-heading">
            <div><span className="eyebrow">Role management</span><h3>{displayName(user)}</h3><p>Only the selected staff roles will be sent to the account-management API.</p></div>
            <button className="icon-button" onClick={onCancel} aria-label="Close role editor"><X size={18} /></button>
        </div>
        {(validationError || error) && <div className="form-alert" role="alert">{validationError || error}</div>}
        <fieldset className="admin-role-fieldset" disabled={saving}>
            <legend>Assigned staff roles</legend>
            <div className="admin-role-options">
                {staffRoles.map(([value, label]) => {
                    const adminLocked = value === 'ADMIN' && !canManageAdminRole
                    return <label className="check-field" key={value} title={adminLocked ? 'Only an active explicit ADMIN may manage the ADMIN role.' : undefined}>
                        <input type="checkbox" checked={roles.includes(value)} onChange={() => toggleRole(value)} disabled={adminLocked} /> {label}
                    </label>
                })}
            </div>
        </fieldset>
        {!canManageAdminRole && <p className="muted-note">ADMIN controls are disabled because the current account is not an active explicit ADMIN.</p>}
        {roles.includes('COLLECTOR') && <p className="muted-note">Removing COLLECTOR is blocked by the backend when the collector has ASSIGNED or IN_PROGRESS work.</p>}
        <div className="form-actions resource-actions">
            <button className="outline-button" type="button" onClick={onCancel} disabled={saving}>Cancel</button>
            <Button type="button" loading={saving} onClick={save}>Save roles</Button>
        </div>
    </section>
}

function StaffTable({ role, data, collectors, updatingId, onView, onEditRoles, onToggle, onPageChange }) {
    const isCollectorTable = role === 'COLLECTOR'
    return <section>
        <div className="admin-section-heading">
            <h3>{roleNames[role]}</h3>
            <p>{data.count} {data.count === 1 ? 'account' : 'accounts'}</p>
        </div>
        {data.results.length === 0 ? (
            <EmptyState title={`No ${roleNames[role].toLowerCase()} found`} text="Try changing the search or account status filter." />
        ) : <>
            <div className="admin-users-table-wrap">
                <table className="admin-users-table">
                    <thead><tr><th>Name</th><th>Contact</th><th>Staff roles</th>{isCollectorTable && <th>Team membership</th>}<th>Status</th><th>Date joined</th><th><span className="sr-only">Actions</span></th></tr></thead>
                    <tbody>{data.results.map((user) => {
                        const collector = collectors[user.id]
                        return <tr key={user.id}>
                            <td><div className="admin-user-name"><span className="admin-user-avatar"><UserRound size={15} /></span><strong>{displayName(user)}</strong></div></td>
                            <td><span className="admin-user-contact">{user.email}<small>{user.phone || 'No phone provided'}</small></span></td>
                            <td><div className="user-roles">{assignedStaffRoles(user.roles).map(([item, label]) => <span className="role-badge" key={item}>{label}</span>)}</div></td>
                            {isCollectorTable && <td>{collector?.has_team ? <span className="team-membership"><Users size={14} />{teamLabel(collector)}</span> : <small className="muted-table">{collector ? 'No team assigned' : 'Team information unavailable'}</small>}</td>}
                            <td><span className={user.is_active ? 'active-badge' : 'inactive-badge'}>{user.is_active ? 'Active' : 'Inactive'}</span></td>
                            <td>{formatDate(user.date_joined)}</td>
                            <td><div className="admin-user-actions">
                                <button className="icon-button" onClick={() => onView(user)} disabled={updatingId !== null} aria-label={`View ${displayName(user)}`}><Eye size={16} /></button>
                                <button className="icon-button" onClick={() => onEditRoles(user)} disabled={updatingId !== null} aria-label={`Manage roles for ${displayName(user)}`} title="Manage staff roles"><Edit3 size={16} /></button>
                                <button className="icon-button" onClick={() => onToggle(user)} disabled={updatingId !== null} aria-label={`${user.is_active ? 'Deactivate' : 'Activate'} ${displayName(user)}`} title={user.is_active ? 'Deactivate account' : 'Activate account'}><Power size={16} /></button>
                            </div></td>
                        </tr>
                    })}</tbody>
                </table>
            </div>
            <div className="admin-users-pagination">
                <span>Showing {data.results.length} of {data.count} accounts</span>
                <div>
                    <button className="outline-button" onClick={() => onPageChange(role, -1)} disabled={!data.previous || updatingId !== null}>Previous</button>
                    <span>Page {data.page || 1}</span>
                    <button className="outline-button" onClick={() => onPageChange(role, 1)} disabled={!data.next || updatingId !== null}>Next</button>
                </div>
            </div>
        </>}
    </section>
}

export default function AdminStaffPage() {
    const { user: currentUser } = useAuth()
    // /auth/me/ returns explicit roles and only succeeds for an active authenticated user.
    const canManageAdminRole = Boolean(currentUser?.roles?.includes('ADMIN'))
    const [data, setData] = useState({ ADMIN: { ...emptyPage }, OPS_MANAGER: { ...emptyPage }, COLLECTOR: { ...emptyPage } })
    const [collectors, setCollectors] = useState({})
    const [collectorEnrichmentFailed, setCollectorEnrichmentFailed] = useState(false)
    const [state, setState] = useState('loading')
    const [error, setError] = useState('')
    const [feedback, setFeedback] = useState('')
    const [searchInput, setSearchInput] = useState('')
    const [search, setSearch] = useState('')
    const [role, setRole] = useState('')
    const [active, setActive] = useState('')
    const [pageByRole, setPageByRole] = useState({ ADMIN: 1, OPS_MANAGER: 1, COLLECTOR: 1 })
    const lastSuccessfulPage = useRef({ ADMIN: 1, OPS_MANAGER: 1, COLLECTOR: 1 })
    const loadSequence = useRef(0)
    const detailSequence = useRef(0)
    const [viewed, setViewed] = useState(null)
    const [editingRoles, setEditingRoles] = useState(null)
    const [roleError, setRoleError] = useState('')
    const [updatingId, setUpdatingId] = useState(null)
    const [invitationOpen, setInvitationOpen] = useState(false)
    const [invitationError, setInvitationError] = useState('')
    const [inviting, setInviting] = useState(false)

    const load = useCallback(async () => {
        const requestId = ++loadSequence.current
        setState('loading')
        setError('')
        const rolesToLoad = role ? [role] : staffRoles.map(([value]) => value)
        try {
            const collectorPromise = rolesToLoad.includes('COLLECTOR')
                ? collectorApi.getAllCollectors().then((records) => ({ records, failed: false })).catch(() => ({ records: null, failed: true }))
                : Promise.resolve({ records: null, failed: false })
            const [responses, collectorResult] = await Promise.all([
                Promise.all(rolesToLoad.map(async (roleValue) => {
                    const params = { page: pageByRole[roleValue], role: roleValue }
                    if (search) params.search = search
                    if (active) params.is_active = active
                    const response = await adminApi.getUsers(params)
                    return [roleValue, { ...response, page: pageByRole[roleValue], results: response.results || [] }]
                })),
                collectorPromise,
            ])
            if (requestId !== loadSequence.current) return
            setData((current) => ({ ...current, ...Object.fromEntries(responses) }))
            if (collectorResult.records) {
                setCollectors(Object.fromEntries(collectorResult.records.map((collector) => [collector.id, collector])))
                setCollectorEnrichmentFailed(false)
            } else if (collectorResult.failed) {
                setCollectorEnrichmentFailed(true)
            } else {
                setCollectorEnrichmentFailed(false)
            }
            responses.forEach(([roleValue]) => { lastSuccessfulPage.current[roleValue] = pageByRole[roleValue] })
            setState('ready')
        } catch (requestError) {
            if (requestId !== loadSequence.current) return
            setPageByRole((current) => ({
                ...current,
                ...Object.fromEntries(rolesToLoad.map((roleValue) => [roleValue, lastSuccessfulPage.current[roleValue]])),
            }))
            setError(getApiError(requestError, 'Staff accounts could not be loaded.'))
            setState('error')
        }
    }, [active, pageByRole, role, search])

    useEffect(() => { load() }, [load])

    const changePage = (roleValue, direction) => {
        setPageByRole((current) => {
            const nextPage = current[roleValue] + direction
            if (nextPage < 1) return current
            return { ...current, [roleValue]: nextPage }
        })
    }

    const resetPages = () => {
        lastSuccessfulPage.current = { ADMIN: 1, OPS_MANAGER: 1, COLLECTOR: 1 }
        setPageByRole({ ADMIN: 1, OPS_MANAGER: 1, COLLECTOR: 1 })
    }
    const submitSearch = (event) => { event.preventDefault(); resetPages(); setSearch(searchInput.trim()) }
    const changeRole = (event) => { resetPages(); setRole(event.target.value) }
    const changeActive = (event) => { resetPages(); setActive(event.target.value) }

    const openDetails = async (user) => {
        const requestId = ++detailSequence.current
        setViewed(null)
        setError('')
        try {
            const details = await adminApi.getUser(user.id)
            let collector = collectors[user.id]
            if (details.roles?.includes('COLLECTOR') && !collector) {
                try {
                    collector = await collectorApi.getCollector(user.id)
                } catch {
                    collector = null
                }
            }
            if (requestId !== detailSequence.current) return
            setViewed({ user: details, collector })
        } catch (requestError) {
            if (requestId !== detailSequence.current) return
            setViewed(null)
            setError(getApiError(requestError, 'Staff details could not be loaded.'))
            setState('ready')
        }
    }

    const closeDetails = () => {
        detailSequence.current += 1
        setViewed(null)
    }

    const openRoleEditor = (user) => {
        setRoleError('')
        setEditingRoles(user)
        setViewed(null)
    }

    const closeRoleEditor = () => {
        setRoleError('')
        setEditingRoles(null)
    }

    const saveRoles = async (roles) => {
        if (!editingRoles || updatingId !== null) return
        const target = editingRoles
        setUpdatingId(target.id)
        setRoleError('')
        setError('')
        setFeedback('')
        try {
            const updated = await adminApi.updateUser(target.id, { roles })
            setViewed((current) => current?.user?.id === target.id ? { ...current, user: updated } : current)
            closeRoleEditor()
            setFeedback(`Roles updated for ${displayName(updated)}.`)
            await load()
        } catch (requestError) {
            setRoleError(getApiError(requestError, 'The staff roles could not be updated.'))
            setState('ready')
        } finally {
            setUpdatingId(null)
        }
    }

    const toggleAccount = async (user) => {
        const action = user.is_active ? 'deactivate' : 'activate'
        const message = user.is_active
            ? `Deactivate ${displayName(user)}? This staff member will no longer be able to use their account.`
            : `Activate ${displayName(user)}? This staff member will regain access to their account.`
        if (!window.confirm(message)) return

        setUpdatingId(user.id)
        setError('')
        setFeedback('')
        try {
            const updated = await adminApi.updateUser(user.id, { is_active: !user.is_active })
            if (viewed?.user.id === user.id) setViewed((current) => ({ ...current, user: updated }))
            setFeedback(`Staff account ${action}d.`)
            await load()
        } catch (requestError) {
            setError(getApiError(requestError, `The staff account could not be ${action}d.`))
            setState('ready')
        } finally {
            setUpdatingId(null)
        }
    }

    const inviteStaff = async (payload) => {
        if (inviting) return
        setInviting(true)
        setInvitationError('')
        setError('')
        setFeedback('')
        try {
            await adminApi.inviteStaff(payload)
            setInvitationOpen(false)
            setFeedback('Staff invitation created. The staff member will receive an email to set their password.')
            await load()
        } catch (requestError) {
            setInvitationError(getApiError(requestError, 'The staff invitation could not be sent.'))
        } finally {
            setInviting(false)
        }
    }

    const rolesToDisplay = role ? [role] : staffRoles.map(([value]) => value)

    return <div className="admin-page">
        <div className="page-title-row">
            <div><span className="eyebrow">Staff accounts</span><h2>Staff management</h2><p className="page-subtitle">Review CleanCity administrators, operations managers and collectors.</p></div>
            <div className="page-actions"><button className="button" onClick={() => { setInvitationError(''); setInvitationOpen(true) }} disabled={inviting}><Plus size={17} /> Invite staff member</button><button className="refresh-button" onClick={load} disabled={state === 'loading' || updatingId !== null || inviting}><RefreshCw size={15} /> Refresh</button></div>
        </div>
        {feedback && <div className="form-success" role="status">{feedback}</div>}
        {invitationOpen && <section className="panel resource-editor collector-editor"><div className="panel-heading"><div><span className="eyebrow">Staff invitation</span><h3>Invite a staff member</h3><p>The account will be created without a password until the invitation is accepted.</p></div><button className="icon-button" onClick={() => setInvitationOpen(false)} aria-label="Close invitation form"><X size={18} /></button></div><StaffInvitationForm saving={inviting} error={invitationError} onSave={inviteStaff} onCancel={() => setInvitationOpen(false)} /></section>}
        {collectorEnrichmentFailed && <div className="form-alert" role="status">Some collector team information is currently unavailable.</div>}
        {viewed && <StaffDetails user={viewed.user} collector={viewed.collector} onClose={closeDetails} />}
        {editingRoles && <StaffRoleEditor key={editingRoles.id} user={editingRoles} canManageAdminRole={canManageAdminRole} saving={updatingId === editingRoles.id} error={roleError} onSave={saveRoles} onCancel={closeRoleEditor} />}
        <form className="admin-users-toolbar" onSubmit={submitSearch}>
            <label className="search-field"><Search size={16} /><input value={searchInput} onChange={(event) => setSearchInput(event.target.value)} placeholder="Search name, email or phone…" aria-label="Search staff" /></label>
            <label className="filter-field"><Filter size={15} /><span>Staff role</span><select value={role} onChange={changeRole} aria-label="Filter by staff role"><option value="">All staff</option>{staffRoles.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></label>
            <label className="filter-field"><span>Status</span><select value={active} onChange={changeActive} aria-label="Filter by account status"><option value="">All accounts</option><option value="true">Active</option><option value="false">Inactive</option></select></label>
            <button className="button" type="submit">Search</button>
        </form>
        {error && state === 'ready' && <div className="form-alert" role="alert">{error}</div>}
        {state === 'loading' && <LoadingState label="Loading staff accounts…" />}
        {state === 'error' && <ErrorState message={error} onRetry={load} />}
        {state === 'ready' && rolesToDisplay.map((roleValue) => <StaffTable key={roleValue} role={roleValue} data={data[roleValue]} collectors={collectors} updatingId={updatingId} onView={openDetails} onEditRoles={openRoleEditor} onToggle={toggleAccount} onPageChange={changePage} />)}
    </div>
}
