import { LoaderCircle } from 'lucide-react'
export default function Button({ children, loading = false, variant = 'primary', className = '', ...props }) { return <button className={`button button-${variant} ${className}`} disabled={loading || props.disabled} {...props}>{loading && <LoaderCircle className="spin" size={17} />}{children}</button> }
