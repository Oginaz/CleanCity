import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import Button from '../../components/Button'
import FormField from '../../components/FormField'
import LogoPattern from '../../components/LogoPattern'
import { authApi } from '../../services/api'

const getApiError = (requestError) => {
    const data = requestError.response?.data
    if (!data) return 'We could not set your password. Please try again.'
    if (typeof data === 'string') return data
    return Object.values(data).flat().join(' ')
        || 'We could not set your password. Please try again.'
}

export default function StaffPasswordSetupPage() {
    const [searchParams] = useSearchParams()
    const uid = searchParams.get('uid')
    const token = searchParams.get('token')
    const invitationValid = Boolean(uid && token)
    const [form, setForm] = useState({ password: '', confirm_password: '' })
    const [error, setError] = useState('')
    const [success, setSuccess] = useState(false)
    const [loading, setLoading] = useState(false)
    const [showPassword, setShowPassword] = useState(false)
    const [showConfirmPassword, setShowConfirmPassword] = useState(false)

    const update = (event) => {
        setForm((current) => ({ ...current, [event.target.name]: event.target.value }))
        setError('')
    }

    const submit = async (event) => {
        event.preventDefault()
        if (!invitationValid || loading) return

        setError('')
        if (!form.password || !form.confirm_password) {
            setError('Enter and confirm your new password.')
            return
        }
        if (form.password !== form.confirm_password) {
            setError('The passwords do not match.')
            return
        }

        setLoading(true)
        try {
            await authApi.staffPasswordSetup({ uid, token, password: form.password })
            setForm({ password: '', confirm_password: '' })
            setSuccess(true)
        } catch (requestError) {
            setError(getApiError(requestError))
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="auth-grid">
            <div className="auth-art">
                <LogoPattern />
                <div>
                    <span className="eyebrow eyebrow-light">Staff access</span>
                    <h1>Set up your CleanCity password.</h1>
                    <p>Choose a secure password for your invited staff account.</p>
                </div>
            </div>
            <div className="auth-form-wrap">
                <div className="auth-form">
                    <div className="auth-title">
                        <span className="eyebrow">Password setup</span>
                        <h1>Welcome to CleanCity.</h1>
                        <p>Set your password to finish accepting your staff invitation.</p>
                    </div>

                    {!invitationValid && (
                        <div className="form-alert">
                            This invitation link is incomplete or invalid. Ask your administrator for a new invitation.
                        </div>
                    )}

                    {success ? (
                        <>
                            <div className="success-alert">Your password has been set. You can now sign in to CleanCity.</div>
                            <Link className="button button-full" to="/login">Go to sign in</Link>
                        </>
                    ) : (
                        <>
                            {error && <div className="form-alert">{error}</div>}
                            <form onSubmit={submit}>
                                <FormField
                                    label="New password"
                                    name="password"
                                    password
                                    showPassword={showPassword}
                                    setShowPassword={setShowPassword}
                                    value={form.password}
                                    onChange={update}
                                    autoComplete="new-password"
                                    minLength="8"
                                    required
                                    disabled={!invitationValid || loading}
                                />
                                <FormField
                                    label="Confirm password"
                                    name="confirm_password"
                                    password
                                    showPassword={showConfirmPassword}
                                    setShowPassword={setShowConfirmPassword}
                                    value={form.confirm_password}
                                    onChange={update}
                                    autoComplete="new-password"
                                    minLength="8"
                                    required
                                    disabled={!invitationValid || loading}
                                />
                                <Button type="submit" loading={loading} disabled={!invitationValid} className="button-full">
                                    Set password
                                </Button>
                            </form>
                        </>
                    )}

                    <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
                </div>
            </div>
        </div>
    )
}
