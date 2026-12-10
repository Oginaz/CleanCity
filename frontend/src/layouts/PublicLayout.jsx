import { Outlet, Link } from 'react-router-dom'
import { Menu, X } from 'lucide-react'
import { useState } from 'react'
import Brand from '../components/Brand'
export default function PublicLayout() { const [open, setOpen] = useState(false); return <div className="site-shell"><header className="site-header"><div className="container nav"><Brand /><button className="mobile-menu" onClick={() => setOpen(!open)} aria-label="Toggle navigation">{open ? <X /> : <Menu />}</button><nav className={open ? 'nav-links nav-open' : 'nav-links'}><a href="/#how-it-works" onClick={() => setOpen(false)}>How it works</a><a href="/#services" onClick={() => setOpen(false)}>Services</a><a href="/#impact" onClick={() => setOpen(false)}>Our impact</a><span className="nav-divider" /><Link className="nav-login" to="/login">Sign in</Link><Link className="button button-small" to="/register">Get started</Link></nav></div></header><Outlet /></div> }
