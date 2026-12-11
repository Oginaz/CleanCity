/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useMemo, useState } from 'react'
import { Edit3, Plus, Users, X } from 'lucide-react'
import Button from '../../components/Button'
import FormField from '../../components/FormField'
import { EmptyState, ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { collectorApi } from '../../services/collectorApi'
import { operationsApi } from '../../services/operationsApi'

function displayName(collector) {
  return `${collector.first_name || ''} ${collector.last_name || ''}`.trim() || collector.email
}

function TeamForm({ initial, saving, error, onSave, onCancel }) {
  const [form, setForm] = useState(initial || { name: '', is_active: true })
  const [selectedCollectors, setSelectedCollectors] = useState(() => (initial?.collectors || []).map(Number))
  const [collectors, setCollectors] = useState([])
  const [collectorState, setCollectorState] = useState('loading')
  const [collectorError, setCollectorError] = useState('')
  const [validationError, setValidationError] = useState('')

  useEffect(() => {
    let mounted = true
    collectorApi.getCollectors().then((records) => {
      if (mounted) { setCollectors(records); setCollectorState('ready') }
    }).catch((requestError) => {
      if (mounted) { setCollectorError(getApiError(requestError, 'Collectors could not be loaded.')); setCollectorState('error') }
    })
    return () => { mounted = false }
  }, [])

  const selectedIds = useMemo(() => new Set(selectedCollectors.map(Number)), [selectedCollectors])
  const selectedInactive = collectors.filter((collector) => selectedIds.has(Number(collector.id)) && !collector.is_active)
  const availableCollectors = collectors.filter((collector) => collector.is_active || selectedIds.has(Number(collector.id)))
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.type === 'checkbox' ? event.target.checked : event.target.value })
  const toggleCollector = (collectorId) => setSelectedCollectors((current) => current.includes(Number(collectorId)) ? current.filter((id) => id !== Number(collectorId)) : [...current, Number(collectorId)])
  const submit = (event) => {
    event.preventDefault()
    setValidationError('')
    if (!form.name.trim()) return setValidationError('Team name is required.')
    if (collectorState !== 'ready') return setValidationError('Wait for the collector list to finish loading before saving.')
    if (selectedInactive.length) return setValidationError('Remove inactive collectors before saving this team.')
    if (!selectedCollectors.length) return setValidationError('Select at least one active collector for this team.')
    onSave({ name: form.name.trim(), is_active: form.is_active, collectors: selectedCollectors })
  }

  return <form className="resource-form team-form" onSubmit={submit}>
    {(validationError || error) && <div className="form-alert" role="alert">{validationError || error}</div>}
    <FormField label="Team name" name="name" value={form.name} onChange={update} required />
    <fieldset className="collector-picker">
      <legend>Collectors</legend>
      <p className="collector-picker-help">Select the active collectors who belong to this team.</p>
      {collectorState === 'loading' && <LoadingState label="Loading collectors…" />}
      {collectorState === 'error' && <div className="form-alert" role="alert">{collectorError}</div>}
      {collectorState === 'ready' && !availableCollectors.length && <p className="collector-picker-empty">No active collectors are available. Create or activate a collector account first.</p>}
      {collectorState === 'ready' && availableCollectors.length > 0 && <div className="collector-options">{availableCollectors.map((collector) => { const inactive = !collector.is_active; return <label className={inactive ? 'collector-option collector-option-inactive' : 'collector-option'} key={collector.id}><input type="checkbox" checked={selectedIds.has(Number(collector.id))} onChange={() => toggleCollector(collector.id)} /><span><strong>{displayName(collector)}</strong><small>{collector.email}{inactive && ' · Inactive account — remove before saving'}</small></span></label> })}</div>}
    </fieldset>
    <label className="check-field"><input type="checkbox" name="is_active" checked={Boolean(form.is_active)} onChange={update} /> Active team</label>
    <div className="form-actions resource-actions"><button className="outline-button" type="button" onClick={onCancel}>Cancel</button><Button type="submit" loading={saving}>{initial ? 'Save changes' : 'Create team'}</Button></div>
  </form>
}

export default function TeamsPage() {
  const [teams, setTeams] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')
  const load = useCallback(async () => { setState('loading'); try { setTeams(await operationsApi.getTeams()); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Teams could not be loaded.')); setState('error') } }, [])
  useEffect(() => { load() }, [load])
  const save = async (payload) => { setSaving(true); setFormError(''); try { if (editing?.id) await operationsApi.updateTeam(editing.id, payload); else await operationsApi.createTeam(payload); setEditing(null); await load() } catch (requestError) { setFormError(getApiError(requestError, 'The team could not be saved.')) } finally { setSaving(false) } }
  const openCreate = () => { setFormError(''); setEditing({}) }
  const openEdit = (team) => { setFormError(''); setEditing(team) }
  return <div className="operations-page"><div className="page-title-row"><div><span className="eyebrow">People and crews</span><h2>Teams</h2><p className="page-subtitle">Coordinate the internal collection teams available for assignments.</p></div>{!editing && <button className="button" onClick={openCreate}><Plus size={17} /> Add team</button>}</div>{state === 'loading' && <LoadingState label="Loading teams…" />}{state === 'error' && <ErrorState message={error} onRetry={load} />}{state === 'ready' && editing && <section className="panel resource-editor"><div className="panel-heading"><div><span className="eyebrow">{editing.id ? 'Edit team' : 'New team'}</span><h3>{editing.id ? 'Update team' : 'Create a team'}</h3></div><button className="icon-button" onClick={() => setEditing(null)} aria-label="Close"><X size={18} /></button></div><TeamForm key={editing.id || 'new'} initial={editing.id ? editing : null} saving={saving} error={formError} onSave={save} onCancel={() => setEditing(null)} /></section>}{state === 'ready' && !editing && !teams.length && <EmptyState title="No teams yet" text="Create a team so managers can allocate collection work." action={<button className="button" onClick={openCreate}><Plus size={16} /> Create team</button>} />}{state === 'ready' && !editing && teams.length > 0 && <div className="resource-grid">{teams.map((team) => <article className="resource-card" key={team.id}><div className="resource-icon"><Users size={20} /></div><div className="resource-copy"><div className="resource-title"><h3>{team.name}</h3><span className={team.is_active ? 'active-badge' : 'inactive-badge'}>{team.is_active ? 'Active' : 'Inactive'}</span></div><p>{team.collectors?.length || 0} collector{team.collectors?.length === 1 ? '' : 's'} assigned</p><small>{team.collectors?.length ? `Collector IDs: ${team.collectors.join(', ')}` : 'No collector membership details available'}</small></div><button className="icon-button" onClick={() => openEdit(team)} aria-label={`Edit ${team.name}`}><Edit3 size={17} /></button></article>)}</div>}</div>
}
