/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useState } from 'react'
import { Edit3, MapPin, Plus, Trash2, X } from 'lucide-react'
import Button from '../../components/Button'
import FormField from '../../components/FormField'
import { EmptyState, ErrorState, getApiError, LoadingState } from '../../components/AsyncState'
import { portalApi } from '../../services/portalApi'

const empty = { label: '', street_address: '', city: '', instructions: '' }

function AddressForm({ initial, saving, onCancel, onSave, error, cities }) {
  const [form, setForm] = useState(initial || empty)
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value })
  const normalizedCity = form.city.trim().toLowerCase()
  const initialCity = initial?.city?.trim().toLowerCase()
  const activeCity = cities.find((city) => city.toLowerCase() === normalizedCity)
  const legacyCityUnchanged = Boolean(initial?.id && normalizedCity && normalizedCity === initialCity && !activeCity)
  const submit = (event) => {
    event.preventDefault()
    if (!activeCity && !legacyCityUnchanged) return
    const payload = { ...form, city: activeCity || form.city.trim() }
    if (legacyCityUnchanged) delete payload.city
    onSave(payload)
  }
  const legacyCity = initial?.id && initial.city && !activeCity
  const noCities = !cities.length
  return <form className="address-form" onSubmit={submit}>
    {error && <div className="form-alert" role="alert">{error}</div>}
    <FormField label="Label" name="label" value={form.label} onChange={update} placeholder="Home, office, shop…" required />
    <FormField label="Street address" name="street_address" value={form.street_address} onChange={update} placeholder="Block C, House 12, Nyali Estate, near Nyali Primary School" required />
    <label className="field"><span>City</span><select name="city" value={form.city} onChange={update} required><option value="">Select an operating city</option>{legacyCity && <option value={initial.city}> {initial.city} — outside current coverage</option>}{cities.map((city) => <option value={city} key={city}>{city}</option>)}</select>{legacyCity && <small className="field-error">This saved address is outside current coverage. Select an active operating city to change it.</small>}{noCities && <small className="field-hint">No active operating cities are available right now.</small>}</label>
    <label className="field"><span>Collection instructions (optional)</span><textarea name="instructions" value={form.instructions || ''} onChange={update} rows="3" placeholder="Blue gate. Bins are by the wall. Call on arrival." /></label>
    <div className="form-actions address-actions"><button className="outline-button" type="button" onClick={onCancel}>Cancel</button><Button type="submit" loading={saving} disabled={noCities && !legacyCityUnchanged || (!activeCity && !legacyCityUnchanged)}>{initial?.id ? 'Save changes' : 'Add address'}</Button></div>
  </form>
}

export default function AddressesPage() {
  const [addresses, setAddresses] = useState([])
  const [cities, setCities] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')
  const [deleting, setDeleting] = useState(null)
  const load = useCallback(async () => { setState('loading'); setError(''); try { const [addressData, areaData] = await Promise.all([portalApi.getAddresses(), portalApi.getServiceAreas()]); const uniqueCities = [...new Map(areaData.map((area) => [area.city.trim().toLowerCase(), area.city.trim()]).filter(([key]) => key)).values()].sort((a, b) => a.localeCompare(b)); setAddresses(addressData); setCities(uniqueCities); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Your addresses and operating cities could not be loaded.')); setState('error') } }, [])
  useEffect(() => { load() }, [load])
  const save = async (payload) => { setSaving(true); setFormError(''); try { if (editing?.id) await portalApi.updateAddress(editing.id, payload); else await portalApi.createAddress(payload); setEditing(null); await load() } catch (requestError) { setFormError(getApiError(requestError, 'We could not save this address.')) } finally { setSaving(false) } }
  const remove = async (address) => { if (!window.confirm(`Delete ${address.label}?`)) return; setDeleting(address.id); try { await portalApi.deleteAddress(address.id); setAddresses((current) => current.filter((item) => item.id !== address.id)) } catch (requestError) { setError(getApiError(requestError, 'This address could not be deleted.')) } finally { setDeleting(null) } }
  const openCreate = () => { setFormError(''); setEditing({}) }
  const openEdit = (address) => { setFormError(''); setEditing(address) }
  return <div className="portal-page"><div className="page-title-row"><div><span className="eyebrow">Your places</span><h2>My addresses</h2><p className="page-subtitle">Keep your collection locations ready for your next request.</p></div>{!editing && <button className="button" onClick={openCreate}><Plus size={17} /> Add address</button>}</div>{state === 'loading' && <LoadingState label="Loading your addresses and operating cities…" />}{state === 'error' && <ErrorState message={error} onRetry={load} />}{state === 'ready' && editing && <div className="panel address-panel"><div className="panel-heading"><div><span className="eyebrow">{editing.id ? 'Edit location' : 'New location'}</span><h3>{editing.id ? 'Update address' : 'Add an address'}</h3></div><button className="icon-button" onClick={() => setEditing(null)} aria-label="Close"><X size={18} /></button></div><AddressForm key={editing.id || 'new'} initial={editing.id ? editing : null} cities={cities} saving={saving} onCancel={() => setEditing(null)} onSave={save} error={formError} /></div>}{state === 'ready' && !editing && !addresses.length && <EmptyState title="No saved addresses" text="Add a collection location so your next request is quicker." action={<button className="button" onClick={openCreate}><Plus size={16} /> Add your first address</button>} />}{state === 'ready' && !editing && addresses.length > 0 && <div className="address-list">{addresses.map((address) => <article className="address-card" key={address.id}><div className="address-icon"><MapPin size={20} /></div><div className="address-copy"><div className="address-name"><h3>{address.label}</h3><span>{address.city}</span></div><p>{address.street_address}</p>{address.instructions && <small>Note: {address.instructions}</small>}</div><div className="address-actions"><button className="icon-button" onClick={() => openEdit(address)} aria-label={`Edit ${address.label}`}><Edit3 size={17} /></button><button className="icon-button danger" onClick={() => remove(address)} disabled={deleting === address.id} aria-label={`Delete ${address.label}`}><Trash2 size={17} /></button></div></article>)}</div>}</div>
}
