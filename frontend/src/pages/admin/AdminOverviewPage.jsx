
import { useEffect, useState } from 'react'
import { ArrowRight, ClipboardList, Layers3, MapPinned, Truck, UserRound, Users } from 'lucide-react'
import { Link } from 'react-router-dom'
import { ErrorState, LoadingState, getApiError } from '../../components/AsyncState'
import { operationsApi } from '../../services/operationsApi'
import { adminApi } from '../../services/adminApi'

export default function AdminOverviewPage() {
    const [data, setData] = useState(null)
    const [state, setState] = useState('loading')
    const [error, setError] = useState('')

    useEffect(() => {
        Promise.all([
            operationsApi.getSummary(),
            operationsApi.getTeams(),
            operationsApi.getVehicles(),
            adminApi.getServices(),
            adminApi.getServiceAreas(),
            operationsApi.getRequests(),
        ])
            .then(([summary, teams, vehicles, services, areas, requests]) => {
                setData({ summary, teams, vehicles, services, areas, requests })
                setState('ready')
            })
            .catch((requestError) => {
                setError(getApiError(requestError, 'Administration data could not be loaded.'))
                setState('error')
            })
    }, [])

    if (state === 'loading') {
        return <LoadingState label="Loading administration overview…" />
    }

    if (state === 'error') {
        return <ErrorState message={error} onRetry={() => window.location.reload()} />
    }

    const counts = data.summary.collection_requests || {}

    const metrics = [
        { label: 'Collection requests', value: data.summary.total, icon: ClipboardList, link: '/operations/requests' },
        { label: 'Pending requests', value: counts.PENDING || 0, icon: ClipboardList, link: '/operations/requests' },
        { label: 'Completed collections', value: counts.COMPLETED || 0, icon: ClipboardList, link: '/operations/analytics' },
        { label: 'Services', value: data.services.length, icon: Layers3, link: '/admin/services' },
        { label: 'Teams', value: data.teams.length, icon: Users, link: '/operations/teams' },
        { label: 'Vehicles', value: data.vehicles.length, icon: Truck, link: '/operations/vehicles' },
        { label: 'Operating cities', value: data.areas.length, icon: MapPinned, link: '/admin/service-areas' },
    ]

    return (
        <div className="admin-page">
            <div className="page-title-row">
                <div>
                    <span className="eyebrow">Company oversight</span>
                    <h2>Administration overview</h2>
                    <p className="page-subtitle">
                        A current view of the CleanCity platform and operating resources.
                    </p>
                </div>
                <Link className="button" to="/operations">
                    <Truck size={17} /> Open operations
                </Link>
            </div>

            <div className="admin-metrics">
                {metrics.map(({ label, value, icon: Icon, link }) => (
                    <Link className="admin-metric" to={link} key={label}>
                        <span className="metric-icon"><Icon size={18} /></span>
                        <small>{label}</small>
                        <strong>{value}</strong>
                        <ArrowRight className="admin-metric-arrow" size={15} />
                    </Link>
                ))}
            </div>

            <div className="admin-columns">
                <section className="panel admin-panel">
                    <span className="eyebrow">Platform coverage</span>
                    <h3>Available management areas</h3>

                    <div className="admin-links">
                        <Link to="/admin/customers">
                            <Users size={17} />
                            <span>
                                <strong>Customers</strong>
                                <small>Review resident and business account access.</small>
                            </span>
                            <ArrowRight size={15} />
                        </Link>

                        <Link to="/admin/staff">
                            <UserRound size={17} />
                            <span>
                                <strong>Staff</strong>
                                <small>Manage staff roles, teams and account access.</small>
                            </span>
                            <ArrowRight size={15} />
                        </Link>

                        <Link to="/admin/services">
                            <Layers3 size={17} />
                            <span>
                                <strong>Services and waste</strong>
                                <small>Review active services and pricing types.</small>
                            </span>
                            <ArrowRight size={15} />
                        </Link>

                        <Link to="/admin/service-areas">
                            <MapPinned size={17} />
                            <span>
                                <strong>Operating cities</strong>
                                <small>
                                    Manage the cities where CleanCity operates and provides waste collection services.
                                </small>
                            </span>
                            <ArrowRight size={15} />
                        </Link>
                    </div>
                </section>

                <section className="panel admin-panel">
                    <span className="eyebrow">Request lifecycle</span>
                    <h3>Current queue</h3>

                    <div className="admin-queue">
                        {[
                            ['PENDING', 'Pending'],
                            ['APPROVED', 'Approved'],
                            ['SCHEDULED', 'Scheduled'],
                            ['ASSIGNED', 'Assigned'],
                            ['IN_PROGRESS', 'In progress'],
                            ['COMPLETED', 'Completed'],
                        ].map(([key, label]) => (
                            <div key={key}>
                                <span>{label}</span>
                                <strong>{counts[key] || 0}</strong>
                            </div>
                        ))}
                    </div>

                    <Link className="text-link" to="/operations/analytics">
                        Open operational analytics <ArrowRight size={15} />
                    </Link>
                </section>
            </div>
        </div>
    )
}
