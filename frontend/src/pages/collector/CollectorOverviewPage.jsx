/* eslint-disable react-hooks/set-state-in-effect */
import { CheckCircle2, ClipboardList, Clock3, RefreshCw, Route } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { useAuth } from '../../context/AuthContext'
import { collectorApi } from '../../services/collectorApi'

const labels = { ASSIGNED: 'Assigned', IN_PROGRESS: 'In progress', COMPLETED: 'Completed' }

export default function CollectorOverviewPage() {
  const { user } = useAuth()
  const [assignments, setAssignments] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const load = useCallback(async () => {
    setState('loading')
    try { setAssignments(await collectorApi.getAssignments()); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Your assignments could not be loaded.')); setState('error') }
  }, [])
  useEffect(() => { load() }, [load])
  if (state === 'loading') return <LoadingState label="Loading your collection work…" />
  if (state === 'error') return <ErrorState message={error} onRetry={load} />
  const assigned = assignments.filter((item) => item.request.status === 'ASSIGNED').length
  const inProgress = assignments.filter((item) => item.request.status === 'IN_PROGRESS').length
  const completed = assignments.filter((item) => item.request.status === 'COMPLETED').length
  return <div className="collector-page"><div className="page-title-row"><div><span className="eyebrow">Field workspace</span><h2>Collector overview</h2><p className="page-subtitle">Your team assignments and collection progress.</p></div><div className="page-actions"><button className="refresh-button" onClick={load}><RefreshCw size={15} /> Refresh</button><Link className="button" to="/collector/assignments"><ClipboardList size={17} /> View assignments</Link></div></div><section className="collector-welcome"><div><span className="eyebrow eyebrow-light">Welcome, {user?.first_name || 'collector'}</span><h2>Keep today’s collections moving.</h2><p>Review the scheduled work assigned to your teams and update each collection as you carry it out.</p></div><Route className="collector-welcome-icon" size={110} strokeWidth={1} /></section><div className="collector-metrics"><div className="collector-metric"><span><ClipboardList size={18} /></span><small>Assigned collections</small><strong>{assigned}</strong></div><div className="collector-metric"><span><Clock3 size={18} /></span><small>In progress</small><strong>{inProgress}</strong></div><div className="collector-metric"><span><CheckCircle2 size={18} /></span><small>Completed</small><strong>{completed}</strong></div></div>{!assignments.length ? <EmptyState title="No assignments yet" text="Assignments for your teams will appear here." action={<Link className="button" to="/collector/assignments">Open assignments</Link>} /> : <section className="collector-summary panel"><div className="section-card-heading"><div><span className="eyebrow">My work</span><h3>Upcoming collection assignments</h3></div><Link className="text-link" to="/collector/assignments">View all</Link></div><div className="collector-summary-list">{assignments.slice(0, 4).map((item) => <div className="collector-summary-row" key={item.id}><span><strong>Request #{item.request.id}</strong><small>{item.request.service.name} · {item.team.name}</small></span><span className={`request-status status-${item.request.status.toLowerCase()}`}>{labels[item.request.status] || item.request.status}</span></div>)}</div></section>}</div>
}
