/* eslint-disable react-hooks/set-state-in-effect */
import { useCallback, useEffect, useState } from 'react'
import { Bell, Check, RefreshCw } from 'lucide-react'
import { Link } from 'react-router-dom'
import { EmptyState, ErrorState, getApiError, LoadingState } from '../../components/AsyncState'
import { portalApi } from '../../services/portalApi'

const date = (value) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value)) : 'Recently'

export default function NotificationsPage() {
  const [items, setItems] = useState([])
  const [state, setState] = useState('loading')
  const [error, setError] = useState('')
  const [savingId, setSavingId] = useState(null)
  const [feedback, setFeedback] = useState('')
  const load = useCallback(async () => { setState('loading'); setError(''); try { setItems(await portalApi.getNotifications()); setState('ready') } catch (requestError) { setError(getApiError(requestError, 'Notifications could not be loaded.')); setState('error') } }, [])
  useEffect(() => { load() }, [load])
  const markRead = async (notification) => { if (notification.read_at) return; setSavingId(notification.id); setFeedback(''); try { const updated = await portalApi.markNotificationRead(notification.id); setItems((current) => current.map((item) => item.id === notification.id ? updated : item)); setFeedback('Notification marked as read.') } catch (requestError) { setError(getApiError(requestError, 'This notification could not be updated.')) } finally { setSavingId(null) } }
  return <div className="portal-page"><div className="page-title-row"><div><span className="eyebrow">Stay informed</span><h2>Notifications</h2><p className="page-subtitle">Updates about your requests and CleanCity account.</p></div>{state === 'ready' && <button className="refresh-button" onClick={load}><RefreshCw size={15} /> Refresh</button>}</div>{error && state === 'ready' && <div className="form-alert" role="alert">{error}</div>}{feedback && <div className="form-success" role="status">{feedback}</div>}{state === 'loading' && <LoadingState label="Loading notifications…" />}{state === 'error' && <ErrorState message={error} onRetry={load} />}{state === 'ready' && !items.length && <EmptyState title="You’re all caught up" text="New updates about your CleanCity activity will appear here." />}{state === 'ready' && items.length > 0 && <div className="notification-list">{items.map((item) => <article className={item.read_at ? 'notification-item' : 'notification-item unread'} key={item.id}><span className="notification-icon"><Bell size={17} /></span><div className="notification-copy"><h3>{item.title}</h3><p>{item.message}</p><small>{date(item.created_at)}</small>{item.request && <Link className="notification-link" to={`/dashboard/requests?request=${item.request}`}>View request</Link>}</div>{!item.read_at && <button className="small-action notification-read" onClick={() => markRead(item)} disabled={savingId === item.id}><Check size={14} /> Mark as read</button>}</article>)}</div>}</div>
}
