import { BarChart3, Bell, ClipboardList, LayoutDashboard, LogOut, Menu, Settings, Truck, UserRound, Users, X } from 'lucide-react'
import { useState } from 'react'
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Brand from '../components/Brand'

const links = [
  { to: '/operations', label: 'Overview', icon: LayoutDashboard },
  { to: '/operations/requests', label: 'Collection requests', icon: ClipboardList },
  { to: '/operations/teams', label: 'Teams', icon: Users },
  { to: '/operations/collectors', label: 'Collectors', icon: UserRound },
  { to: '/operations/vehicles', label: 'Vehicles', icon: Truck },
  { to: '/operations/assignments', label: 'Assignments', icon: ClipboardList },
  { to: '/operations/analytics', label: 'Analytics', icon: BarChart3 },
]

export default function OperationsLayout() { const [open, setOpen] = useState(false); const { user, logout } = useAuth(); const location = useLocation(); const navigate = useNavigate(); const signOut = async () => { await logout(); navigate('/') }; return <div className="dashboard-shell operations-shell"><aside className={open ? 'sidebar sidebar-open' : 'sidebar'}><div className="sidebar-top"><Brand /><button className="mobile-menu sidebar-close" onClick={() => setOpen(false)} aria-label="Close navigation"><X /></button></div><div className="operations-label">Operations workspace</div><nav className="side-nav">{links.map(({ to, label, icon: Icon }) => <Link key={to} className={location.pathname === to ? 'side-link active' : 'side-link'} to={to} onClick={() => setOpen(false)}><Icon size={18} />{label}</Link>)}</nav><div className="sidebar-bottom"><Link className="side-link" to="/dashboard/notifications"><Bell size={18} />Notifications</Link><Link className={location.pathname === '/operations/profile' ? 'side-link active' : 'side-link'} to="/operations/profile"><Settings size={18} />Account settings</Link><button className="side-link side-button" onClick={signOut}><LogOut size={18} />Sign out</button></div></aside><div className="dashboard-content"><header className="dashboard-header"><button className="mobile-menu" onClick={() => setOpen(true)} aria-label="Open navigation"><Menu /></button><div className="dashboard-heading"><span className="eyebrow">Operations workspace</span><h1>Good day, {user?.first_name || 'manager'}</h1></div><div className="user-chip"><span className="avatar">{user?.first_name?.[0] || user?.email?.[0]?.toUpperCase()}</span><span className="user-chip-name">{user?.first_name || user?.email}</span><UserIcon /></div></header><main className="dashboard-main"><Outlet /></main></div></div> }
function UserIcon() { return <span className="user-icon"><Users size={15} /></span> }
