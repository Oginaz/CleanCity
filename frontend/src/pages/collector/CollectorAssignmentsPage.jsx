/* eslint-disable react-hooks/set-state-in-effect */
import { CheckCircle2, ClipboardList, MapPin, RefreshCw } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Button from '../../components/Button'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { collectorApi } from '../../services/collectorApi'

const labels = { ASSIGNED: 'Assigned', IN_PROGRESS: 'In progress', COMPLETED: 'Completed' }
const date = (value) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value)) : 'Not provided'

function AssignmentCard({ assignment, actionId, onTransition }) {
  const { request } = assignment
  const customer = [request.customer.first_name, request.customer.last_name].filter(Boolean).join(' ') || 'Customer'
  return <article className="collector-assignment-card"><div className="collector-assignment-heading"><div><span className="eyebrow">Assignment #{assignment.id}</span><h3>Request #{request.id}</h3></div><span className={`request-status status-${request.status.toLowerCase()}`}>{labels[request.status] || request.status}</span></div><div className="collector-assignment-grid"><div><small>Customer</small><strong>{customer}</strong></div><div><small>Service</small><strong>{request.service.name}</strong></div><div><small>Team and vehicle</small><strong>{assignment.team.name} · {assignment.vehicle.registration_number}</strong></div><div><small>Scheduled window</small><strong>{date(assignment.scheduled_start)}</strong><span>to {date(assignment.scheduled_end)}</span></div></div><div className="collector-assignment-location"><MapPin size={16} /><span>{request.address.label}: {request.address.street_address}, {request.address.city}</span></div><div className="collector-assignment-actions">{request.status === 'ASSIGNED' && <Button className="button-small" loading={actionId === `${assignment.id}:start`} onClick={() => onTransition(assignment.id, 'start')}>Start collection</Button>}{request.status === 'IN_PROGRESS' && <Button className="button-small" loading={actionId === `${assignment.id}:complete`} onClick={() => onTransition(assignment.id, 'complete')}>Complete collection <CheckCircle2 size={15} /></Button>}{request.status === 'COMPLETED' && <span className="collector-complete-note"><CheckCircle2 size={16} /> Collection completed</span>}</div></article>
}

export default function CollectorAssignmentsPage() {
  const [assignments, setAssignments] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [actionId, setActionId] = useState('')
  const load = useCallback(async () => { setState('loading'); try { setAssignments(await collectorApi.getAssignments()); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Your assignments could not be loaded.')); setState('error') } }, [])
  useEffect(() => { load() }, [load])
  const transition = async (id, action) => { setActionId(`${id}:${action}`); setError(''); try { const updated = action === 'start' ? await collectorApi.startAssignment(id) : await collectorApi.completeAssignment(id); setAssignments((current) => current.map((item) => item.id === id ? updated : item)) } catch (requestError) { setError(getApiError(requestError, 'The collection status could not be updated.')) } finally { setActionId('') } }
  if (state === 'loading') return <LoadingState label="Loading your assignments…" />
  if (state === 'error') return <ErrorState message={error} onRetry={load} />
  return <div className="collector-page"><div className="page-title-row"><div><span className="eyebrow">Field work</span><h2>My assignments</h2><p className="page-subtitle">Collection jobs assigned to your teams.</p></div><div className="page-actions"><button className="refresh-button" onClick={load}><RefreshCw size={15} /> Refresh</button><Link className="text-link" to="/collector"><ClipboardList size={16} /> Overview</Link></div></div>{error && <div className="form-alert ops-alert">{error}</div>}{!assignments.length ? <EmptyState title="No assignments yet" text="There are no collection jobs assigned to your teams." /> : <div className="collector-assignment-list">{assignments.map((assignment) => <AssignmentCard assignment={assignment} actionId={actionId} onTransition={transition} key={assignment.id} />)}</div>}</div>
}
