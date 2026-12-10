import { AlertCircle, Inbox, LoaderCircle } from 'lucide-react'

export function LoadingState({ label = 'Loading…' }) { return <div className="async-state"><LoaderCircle className="spin" size={22} /><span>{label}</span></div> }
export function EmptyState({ title, text, action }) { return <div className="async-state async-empty"><span className="async-icon"><Inbox size={21} /></span><h3>{title}</h3><p>{text}</p>{action}</div> }
export function ErrorState({ message = 'Something went wrong while loading this page.', onRetry }) { return <div className="async-state async-error"><span className="async-icon"><AlertCircle size={21} /></span><h3>We couldn’t load this</h3><p>{message}</p>{onRetry && <button className="outline-button" onClick={onRetry}>Try again</button>}</div> }

// eslint-disable-next-line react-refresh/only-export-components
export function getApiError(error, fallback = 'Please check your details and try again.') {
  const data = error?.response?.data
  if (!data) return fallback
  if (typeof data.detail === 'string') return data.detail
  return Object.entries(data).flatMap(([field, messages]) => `${field.replaceAll('_', ' ')}: ${Array.isArray(messages) ? messages.join(' ') : messages}`).join(' ')
}
