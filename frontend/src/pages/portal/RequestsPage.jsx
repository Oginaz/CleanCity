import { useCallback, useEffect, useMemo, useState } from 'react'
/* eslint-disable react-hooks/set-state-in-effect */
import { CalendarDays, ChevronDown, Clock3, MapPin, Plus, RefreshCw } from 'lucide-react'
import { Link, useSearchParams } from 'react-router-dom'
import { portalApi } from '../../services/portalApi'
import { EmptyState, ErrorState, getApiError, LoadingState } from '../../components/AsyncState'

const labels = { PENDING: 'Pending', APPROVED: 'Approved', SCHEDULED: 'Scheduled', ASSIGNED: 'Assigned', IN_PROGRESS: 'In progress', COMPLETED: 'Completed', CANCELLED: 'Cancelled', REJECTED: 'Rejected', FAILED: 'Failed' }
const label = (status) => labels[status] || status?.replaceAll('_', ' ') || 'Not recorded'
const statusClass = (status = '') => `request-status status-${status.toLowerCase()}`
const formatDate = (value) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value)) : 'Date not provided'

function RequestTimeline({ history }) {
  if (!history?.length) return <div className="request-history-empty">No status history has been recorded for this request yet.</div>
  return <div className="request-timeline">{history.map((entry) => <div className="request-timeline-entry" key={entry.id}><span className="timeline-dot" /><div><strong>{label(entry.from_status)} <span>→</span> {label(entry.to_status)}</strong><small>{formatDate(entry.created_at)} · {entry.actor_name || 'System'}</small><p>No additional note was recorded.</p></div></div>)}</div>
}

function RequestCard({ request, service, address, initialOpen }) {
  const [open, setOpen] = useState(initialOpen)
  return <article className="request-card"><div className="request-card-main"><div className="request-id"><span className="request-mark"><CalendarDays size={17} /></span><div><small>Request #{request.id}</small><h3>{service?.name || `Service #${request.service}`}</h3></div></div><span className={statusClass(request.status)}>{label(request.status)}</span><button className="request-expand" onClick={() => setOpen(!open)} aria-expanded={open}>{open ? 'Hide details' : 'View details'}<ChevronDown className={open ? 'rotate' : ''} size={16} /></button></div>{open && <div className="request-details request-details-expanded"><div><small>Requested date</small><strong>{formatDate(request.requested_for)}</strong></div><div><small>Collection address</small><strong><MapPin size={14} />{address ? `${address.label} · ${address.street_address}, ${address.city}` : `Address #${request.address}`}</strong></div>{request.quantity != null && <div><small>Quantity</small><strong>{request.quantity}</strong></div>}{request.notes && <div><small>Notes</small><strong>{request.notes}</strong></div>}<div><small>Submitted</small><strong>{formatDate(request.created_at)}</strong></div><div><small>Last updated</small><strong>{formatDate(request.updated_at)}</strong></div><div className="request-history"><div className="request-history-heading"><Clock3 size={15} /><strong>Status history</strong></div><RequestTimeline history={request.status_history} /></div></div>}</article>
}

export default function RequestsPage() {
  const [searchParams] = useSearchParams()
  const [requests, setRequests] = useState([])
  const [services, setServices] = useState([])
  const [addresses, setAddresses] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const load = useCallback(async () => { setState('loading'); setError(''); try { const [requestData, serviceData, addressData] = await Promise.all([portalApi.getRequests(), portalApi.getServices(), portalApi.getAddresses()]); setRequests(requestData); setServices(serviceData); setAddresses(addressData); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Your requests could not be loaded.')); setState('error') } }, [])
  useEffect(() => { load() }, [load])
  const serviceMap = useMemo(() => new Map(services.map((item) => [item.id, item])), [services])
  const addressMap = useMemo(() => new Map(addresses.map((item) => [item.id, item])), [addresses])
  const focusId = searchParams.get('request')
  return <div className="portal-page"><div className="page-title-row"><div><span className="eyebrow">My activity</span><h2>Collection requests</h2><p className="page-subtitle">View your requests and follow each collection stage.</p></div><Link className="button" to="/dashboard/requests/new"><Plus size={17} /> New request</Link></div>{state === 'loading' && <LoadingState label="Loading your requests…" />}{state === 'error' && <ErrorState message={error} onRetry={load} />}{state === 'ready' && !requests.length && <EmptyState title="No collection requests yet" text="When you’re ready, create your first request and we’ll take it from there." action={<Link className="button" to="/dashboard/requests/new">Create a request</Link>} />}{state === 'ready' && requests.length > 0 && <div className="request-list">{requests.map((request) => <RequestCard key={request.id} request={request} service={serviceMap.get(request.service)} address={addressMap.get(request.address)} initialOpen={String(request.id) === focusId} />)}<button className="refresh-button" onClick={load}><RefreshCw size={15} /> Refresh requests</button></div>}</div>
}
