import { Link, Outlet } from 'react-router-dom'
import Brand from '../components/Brand'
import { ArrowLeft } from 'lucide-react'
export default function AuthLayout() { return <div className="auth-shell"><header className="auth-header container"><Brand /><Link className="back-link" to="/"><ArrowLeft size={16} /> Back to home</Link></header><main className="auth-main"><Outlet /></main></div> }
