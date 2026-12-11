/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useMemo, useState } from 'react'
import { Edit3, Mail, Phone, Search, Users, X } from 'lucide-react'
import Button from '../../components/Button'
import FormField from '../../components/FormField'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { collectorApi } from '../../services/collectorApi'

function CollectorForm({ initial, saving, error, onSave, onCancel }) {
  const [form, setForm] = useState(initial)
  const [validationError, setValidationError] = useState('')
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.type === 'checkbox' ? event.target.checked : event.target.value })
  const submit = (event) => {
    event.preventDefault()
    setValidationError('')
    if (!form.first_name.trim() || !form.last_name.trim() || !form.email.trim()) return setValidationError('First name, last name and email are required.')
    const payload = { first_name: form.first_name.trim(), last_name: form.last_name.trim(), email: form.email.trim(), phone: form.phone.trim(), is_active: form.is_active }
    onSave(payload)
  }
  return <form className="collector-form" onSubmit={submit}>
    {(validationError || error) && <div className="form-alert" role="alert">{validationError || error}</div>}
    <div className="field-row"><FormField label="First name" name="first_name" value={form.first_name} onChange={update} required /><FormField label="Last name" name="last_name" value={form.last_name} onChange={update} required /></div>
    <div className="field-row"><FormField label="Email" name="email" type="email" value={form.email} onChange={update} required /><FormField label="Phone" name="phone" type="tel" value={form.phone || ''} onChange={update} /></div>
    {initial && <label className="check-field"><input type="checkbox" name="is_active" checked={Boolean(form.is_active)} onChange={update} /> Active collector account</label>}
    <div className="form-actions resource-actions"><button className="outline-button" type="button" onClick={onCancel}>Cancel</button><Button type="submit" loading={saving}>{initial ? 'Save changes' : 'Create collector'}</Button></div>
  </form>
}

export default function CollectorsPage() {
  const [collectors, setCollectors] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('all')
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')
  const [feedback, setFeedback] = useState('')
  const load = useCallback(async () => { setState('loading'); setError(''); try { setCollectors(await collectorApi.getCollectors()); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Collectors could not be loaded.')); setState('error') } }, [])
  useEffect(() => { load() }, [load])
  const visibleCollectors = useMemo(() => collectors.filter((collector) => {
    const searchable = `${collector.first_name || ''} ${collector.last_name || ''} ${collector.email || ''} ${collector.phone || ''}`.toLowerCase()
    return searchable.includes(query.toLowerCase()) && (status === 'all' || (status === 'active' ? collector.is_active : !collector.is_active))
  }), [collectors, query, status])
  const save = async (payload) => { if (!editing?.id) return; setSaving(true); setFormError(''); setFeedback(''); try { await collectorApi.updateCollector(editing.id, payload); setEditing(null); setFeedback('Collector details updated.'); await load() } catch (requestError) { setFormError(getApiError(requestError, 'The collector could not be saved.')) } finally { setSaving(false) } }
  const toggleActive = async (collector) => { if (collector.is_active && !window.confirm(`Deactivate ${collector.first_name} ${collector.last_name}? They will no longer be available for team assignments.`)) return; setFeedback(''); try { await collectorApi.updateCollector(collector.id, { is_active: !collector.is_active }); setFeedback(collector.is_active ? 'Collector deactivated.' : 'Collector activated.'); await load() } catch (requestError) { setFeedback(getApiError(requestError, 'The collector status could not be changed.')) } }
  const startEdit = (collector) => { setFeedback(''); setFormError(''); setEditing(collector) }
  return <div className="operations-page"><div className="page-title-row"><div><span className="eyebrow">People and crews</span><h2>Collectors</h2><p className="page-subtitle">Manage the CleanCity staff accounts that carry out collection work.</p></div></div>
    {feedback && <div className="success-alert" role="status">{feedback}</div>}
    {state === 'loading' && <LoadingState label="Loading collectors…" />}{state === 'error' && <ErrorState message={error} onRetry={load} />}
    {state === 'ready' && editing && <section className="panel resource-editor collector-editor"><div className="panel-heading"><div><span className="eyebrow">Edit collector</span><h3>Update collector account</h3></div><button className="icon-button" onClick={() => setEditing(null)} aria-label="Close"><X size={18} /></button></div><CollectorForm initial={editing} saving={saving} error={formError} onSave={save} onCancel={() => setEditing(null)} /></section>}
    {state === 'ready' && !editing && <><div className="ops-toolbar"><label className="search-field"><Search size={16} /><span className="sr-only">Search collectors</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search by name, email or phone" /></label><label className="filter-field"><span>Status</span><select value={status} onChange={(event) => setStatus(event.target.value)}><option value="all">All</option><option value="active">Active</option><option value="inactive">Inactive</option></select></label></div>{!collectors.length ? <EmptyState title="No collectors yet" text="Collector accounts are created through the administrator staff invitation workflow." /> : !visibleCollectors.length ? <EmptyState title="No matching collectors" text="Try a different search or status filter." /> : <div className="collector-table-wrap"><table className="collector-table"><thead><tr><th>Collector</th><th>Contact</th><th>Team membership</th><th>Status</th><th><span className="sr-only">Actions</span></th></tr></thead><tbody>{visibleCollectors.map((collector) => <tr key={collector.id}><td><strong>{collector.first_name} {collector.last_name}</strong><small>Collector account #{collector.id}</small></td><td><span><Mail size={13} />{collector.email}</span>{collector.phone && <span><Phone size={13} />{collector.phone}</span>}</td><td>{collector.has_team ? <span className="team-membership"><Users size={14} />{collector.team_names?.join(', ') || 'Assigned team'}</span> : <small className="muted-table">No team assigned</small>}</td><td><span className={collector.is_active ? 'active-badge' : 'inactive-badge'}>{collector.is_active ? 'Active' : 'Inactive'}</span></td><td><div className="collector-actions"><button className="icon-button" onClick={() => startEdit(collector)} aria-label={`Edit ${collector.first_name} ${collector.last_name}`}><Edit3 size={16} /></button><button className="small-action" onClick={() => toggleActive(collector)}>{collector.is_active ? 'Deactivate' : 'Activate'}</button></div></td></tr>)}</tbody></table></div>}</>}
  </div>
}
