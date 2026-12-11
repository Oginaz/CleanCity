import { useEffect, useMemo, useState } from 'react'
import { ArrowLeft, CalendarDays, Info } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import Button from '../../components/Button'
import FormField from '../../components/FormField'
import { ErrorState, getApiError, LoadingState } from '../../components/AsyncState'
import { portalApi } from '../../services/portalApi'

const initial = { service: '', address: '', requested_for: '', quantity: '', notes: '' }
const fieldMessage = (value) => value?.join?.(' ') || value
const localDateTimeValue = () => {
  const now = new Date()
  const pad = (value) => String(value).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}T${pad(now.getHours())}:${pad(now.getMinutes())}`
}

export default function NewRequestPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState(initial)
  const [services, setServices] = useState([])
  const [addresses, setAddresses] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [fieldErrors, setFieldErrors] = useState({})
  const [saving, setSaving] = useState(false)
  useEffect(() => { Promise.all([portalApi.getServices(), portalApi.getAddresses()]).then(([serviceData, addressData]) => { setServices(serviceData); setAddresses(addressData); setState('ready') }).catch((requestError) => { setError(getApiError(requestError, 'Services and addresses could not be loaded.')); setState('error') }) }, [])
  const selectedService = useMemo(() => services.find((service) => String(service.id) === form.service), [services, form.service])
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value })
  const submit = async (event) => {
    event.preventDefault(); if (saving) return; setFieldErrors({}); setError('')
    const requestedFor = new Date(form.requested_for)
    if (!form.requested_for || Number.isNaN(requestedFor.getTime())) {
      setFieldErrors({ requested_for: 'Please choose a valid future date and time.' })
      setError('Please choose a valid future date and time before submitting.')
      return
    }
    const payload = { service: Number(form.service), address: Number(form.address), requested_for: requestedFor.toISOString(), notes: form.notes }
    if (selectedService?.pricing_type === 'QUANTITY' && form.quantity) payload.quantity = form.quantity
    setSaving(true)
    try { await portalApi.createRequest(payload); navigate('/dashboard/requests', { state: { created: true } }) } catch (requestError) { const data = requestError.response?.data; setFieldErrors(data && typeof data === 'object' ? data : {}); setError(getApiError(requestError, 'We could not submit this request.')) } finally { setSaving(false) }
  }
  if (state === 'loading') return <LoadingState label="Loading available services…" />
  if (state === 'error') return <ErrorState message={error} onRetry={() => window.location.reload()} />
  return <div className="portal-page form-page"><Link className="back-link page-back" to="/dashboard/requests"><ArrowLeft size={16} /> Back to requests</Link><div className="page-title-row form-title-row"><div><span className="eyebrow">New request</span><h2>Arrange a collection</h2><p className="page-subtitle">Choose a place, a service and a time that works for you.</p></div></div><form className="portal-form" onSubmit={submit}>
    {error && <div className="form-alert">{error}</div>}
    <div className="form-section"><div className="form-section-title"><span className="form-step">01</span><div><h3>Collection details</h3><p>Tell us what you need collected.</p></div></div><label className="field"><span>Service</span><select name="service" value={form.service} onChange={update} required><option value="">Select a service</option>{services.map((service) => <option value={service.id} key={service.id}>{service.name}</option>)}</select>{fieldErrors.service && <small className="field-error">{fieldMessage(fieldErrors.service)}</small>}</label>{selectedService?.pricing_type === 'QUANTITY' && <FormField label="Quantity" name="quantity" type="number" min="0.001" step="0.001" value={form.quantity} onChange={update} placeholder="e.g. 2" required error={fieldMessage(fieldErrors.quantity)} />}<label className="field"><span>Collection address</span><select name="address" value={form.address} onChange={update} required><option value="">Select an address</option>{addresses.map((address) => <option value={address.id} key={address.id}>{address.label} · {address.street_address}, {address.city}</option>)}</select>{fieldErrors.address && <small className="field-error">{fieldMessage(fieldErrors.address)}</small>}{!addresses.length && <small className="field-hint">Add an address before creating a request. <Link to="/dashboard/addresses">Add address</Link></small>}</label></div>
    <div className="form-section"><div className="form-section-title"><span className="form-step">02</span><div><h3>When should we come?</h3><p>Select your preferred collection date and time.</p></div></div><FormField label="Requested date and time" name="requested_for" type="datetime-local" value={form.requested_for} onChange={update} min={localDateTimeValue()} required error={fieldMessage(fieldErrors.requested_for)} /></div>
    <div className="form-section"><div className="form-section-title"><span className="form-step">03</span><div><h3>Anything we should know?</h3><p>Optional instructions help our team prepare.</p></div></div><label className="field"><span>Notes</span><textarea name="notes" value={form.notes} onChange={update} rows="4" maxLength="2000" placeholder="Add collection instructions or useful context…" /></label></div>
    <div className="form-actions"><span><Info size={15} /> Your request will begin as pending until reviewed.</span><Button type="submit" loading={saving} disabled={!addresses.length}>Submit request <CalendarDays size={16} /></Button></div>
  </form></div>
}
