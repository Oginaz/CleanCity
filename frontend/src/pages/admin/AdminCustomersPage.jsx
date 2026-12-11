/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useRef, useState } from 'react'
import { Eye, Filter, Power, RefreshCw, Search, UserRound, X } from 'lucide-react'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { adminApi } from '../../services/adminApi'

const customerRoles = [
    ['RESIDENT', 'Residents'],
    ['BUSINESS', 'Businesses'],
]
const roleNames = Object.fromEntries(customerRoles)
const emptyPage = { results: [], count: 0, next: null, previous: null }

const displayName = (user) => `${user.first_name || ''} ${user.last_name || ''}`.trim() || 'Unnamed customer'
const formatDate = (value) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' }).format(new Date(value)) : '—'

function CustomerDetails({ user, onClose }) {
    return <section className="panel admin-user-details">
        <div className="panel-heading">
            <div><span className="eyebrow">Customer details</span><h3>{displayName(user)}</h3></div>
            <button className="icon-button" onClick={onClose} aria-label="Close customer details"><X size={18} /></button>
        </div>
        <div className="admin-user-detail-grid">
            <div><small>Email</small><strong>{user.email}</strong></div>
            <div><small>Phone</small><strong>{user.phone || 'Not provided'}</strong></div>
            <div><small>Customer type</small><strong>{user.roles?.map((role) => roleNames[role] || role).join(', ') || 'Unknown'}</strong></div>
            <div><small>Account status</small><strong>{user.is_active ? 'Active' : 'Inactive'}</strong></div>
            <div><small>Date joined</small><strong>{formatDate(user.date_joined)}</strong></div>
        </div>
    </section>
}

function CustomerTable({ role, data, updatingId, onView, onToggle, onPageChange }) {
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
                    <thead><tr><th>Name</th><th>Contact</th><th>Status</th><th>Date joined</th><th><span className="sr-only">Actions</span></th></tr></thead>
                    <tbody>{data.results.map((user) => <tr key={user.id}>
                        <td><div className="admin-user-name"><span className="admin-user-avatar"><UserRound size={15} /></span><strong>{displayName(user)}</strong></div></td>
                        <td><span className="admin-user-contact">{user.email}<small>{user.phone || 'No phone provided'}</small></span></td>
                        <td><span className={user.is_active ? 'active-badge' : 'inactive-badge'}>{user.is_active ? 'Active' : 'Inactive'}</span></td>
                        <td>{formatDate(user.date_joined)}</td>
                        <td><div className="admin-user-actions">
                            <button className="icon-button" onClick={() => onView(user)} disabled={updatingId !== null} aria-label={`View ${displayName(user)}`}><Eye size={16} /></button>
                            <button className="icon-button" onClick={() => onToggle(user)} disabled={updatingId !== null} aria-label={`${user.is_active ? 'Deactivate' : 'Activate'} ${displayName(user)}`} title={user.is_active ? 'Deactivate account' : 'Activate account'}><Power size={16} /></button>
                        </div></td>
                    </tr>)}</tbody>
                </table>
            </div>
            <div className="admin-users-pagination">
                <span>Showing {data.results.length} of {data.count} accounts</span>
                <div>
                    <button className="outline-button" onClick={() => onPageChange(role, -1)} disabled={!data.previous || updatingId !== null}>Previous</button>
                    <span>Page {getPageLabel(data)}</span>
                    <button className="outline-button" onClick={() => onPageChange(role, 1)} disabled={!data.next || updatingId !== null}>Next</button>
                </div>
            </div>
        </>}
    </section>
}

function getPageLabel(data) {
    return data.page || 1
}

export default function AdminCustomersPage() {
    const [data, setData] = useState({ RESIDENT: { ...emptyPage }, BUSINESS: { ...emptyPage } })
    const [state, setState] = useState('loading')
    const [error, setError] = useState('')
    const [feedback, setFeedback] = useState('')
    const [searchInput, setSearchInput] = useState('')
    const [search, setSearch] = useState('')
    const [role, setRole] = useState('')
    const [active, setActive] = useState('')
    const [pageByRole, setPageByRole] = useState({ RESIDENT: 1, BUSINESS: 1 })
    const lastSuccessfulPage = useRef({ RESIDENT: 1, BUSINESS: 1 })
    const loadSequence = useRef(0)
    const [viewed, setViewed] = useState(null)
    const [updatingId, setUpdatingId] = useState(null)

    const load = useCallback(async () => {
        const requestId = ++loadSequence.current
        setState('loading')
        setError('')
        const rolesToLoad = role ? [role] : customerRoles.map(([value]) => value)
        try {
            const responses = await Promise.all(rolesToLoad.map(async (roleValue) => {
                const params = { page: pageByRole[roleValue], role: roleValue }
                if (search) params.search = search
                if (active) params.is_active = active
                const response = await adminApi.getUsers(params)
                return [roleValue, { ...response, page: pageByRole[roleValue], results: response.results || [] }]
            }))
            if (requestId !== loadSequence.current) return
            setData((current) => ({ ...current, ...Object.fromEntries(responses) }))
            responses.forEach(([roleValue]) => { lastSuccessfulPage.current[roleValue] = pageByRole[roleValue] })
            setState('ready')
        } catch (requestError) {
            if (requestId !== loadSequence.current) return
            setPageByRole((current) => ({
                ...current,
                ...Object.fromEntries(rolesToLoad.map((roleValue) => [roleValue, lastSuccessfulPage.current[roleValue]])),
            }))
            setError(getApiError(requestError, 'Customer accounts could not be loaded.'))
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
        lastSuccessfulPage.current = { RESIDENT: 1, BUSINESS: 1 }
        setPageByRole({ RESIDENT: 1, BUSINESS: 1 })
    }
    const submitSearch = (event) => { event.preventDefault(); resetPages(); setSearch(searchInput.trim()) }
    const changeRole = (event) => { resetPages(); setRole(event.target.value) }
    const changeActive = (event) => { resetPages(); setActive(event.target.value) }

    const openDetails = async (user) => {
        setViewed(null)
        setError('')
        try {
            setViewed(await adminApi.getUser(user.id))
            setError('')
        } catch (requestError) {
            setError(getApiError(requestError, 'Customer details could not be loaded.'))
            setState('ready')
        }
    }

    const toggleAccount = async (user) => {
        const action = user.is_active ? 'deactivate' : 'activate'
        const message = user.is_active
            ? `Deactivate ${displayName(user)}? This customer will no longer be able to use their account.`
            : `Activate ${displayName(user)}? This customer will regain access to their account.`
        if (!window.confirm(message)) return

        setUpdatingId(user.id)
        setError('')
        setFeedback('')
        try {
            const updated = await adminApi.updateUser(user.id, { is_active: !user.is_active })
            if (viewed?.id === user.id) setViewed(updated)
            setFeedback(`Customer account ${action}d.`)
            await load()
        } catch (requestError) {
            setError(getApiError(requestError, `The customer account could not be ${action}d.`))
            setState('ready')
        } finally {
            setUpdatingId(null)
        }
    }

    const rolesToDisplay = role ? [role] : customerRoles.map(([value]) => value)

    return <div className="admin-page">
        <div className="page-title-row">
            <div><span className="eyebrow">Customer accounts</span><h2>Customer management</h2><p className="page-subtitle">Review resident and business accounts and manage their access to CleanCity.</p></div>
            <button className="refresh-button" onClick={load} disabled={state === 'loading' || updatingId !== null}><RefreshCw size={15} /> Refresh</button>
        </div>
        {feedback && <div className="form-success" role="status">{feedback}</div>}
        {viewed && <CustomerDetails user={viewed} onClose={() => setViewed(null)} />}
        <form className="admin-users-toolbar" onSubmit={submitSearch}>
            <label className="search-field"><Search size={16} /><input value={searchInput} onChange={(event) => setSearchInput(event.target.value)} placeholder="Search name, email or phone…" aria-label="Search customers" /></label>
            <label className="filter-field"><Filter size={15} /><span>Customer type</span><select value={role} onChange={changeRole} aria-label="Filter by customer type"><option value="">All customers</option>{customerRoles.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></label>
            <label className="filter-field"><span>Status</span><select value={active} onChange={changeActive} aria-label="Filter by account status"><option value="">All accounts</option><option value="true">Active</option><option value="false">Inactive</option></select></label>
            <button className="button" type="submit">Search</button>
        </form>
        {error && state === 'ready' && <div className="form-alert" role="alert">{error}</div>}
        {state === 'loading' && <LoadingState label="Loading customer accounts…" />}
        {state === 'error' && <ErrorState message={error} onRetry={load} />}
        {state === 'ready' && rolesToDisplay.map((roleValue) => <CustomerTable key={roleValue} role={roleValue} data={data[roleValue]} updatingId={updatingId} onView={openDetails} onToggle={toggleAccount} onPageChange={changePage} />)}
    </div>
}
