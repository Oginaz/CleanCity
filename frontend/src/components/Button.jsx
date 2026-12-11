import { LoaderCircle } from 'lucide-react'
export default function Button({ children, loading = false, variant = 'primary', className = '', disabled = false, ...props }) { return <button className={`button button-${variant} ${className}`} disabled={loading || disabled} {...props}>{loading && <LoaderCircle className="spin" size={17} />}{children}</button> }
