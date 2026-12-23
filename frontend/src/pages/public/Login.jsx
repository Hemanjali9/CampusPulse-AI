import { useCallback, useEffect, useRef, useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Eye, EyeOff, LockKeyhole } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../../contexts/AuthContext'
import { apiErrorMessage } from '../../services/api'

const schema = z.object({
  email: z.string().email('Enter a valid college email'),
  password: z.string().min(1, 'Password is required'),
})

const portals = [
  { role: 'STUDENT', title: 'Student', description: 'Submit and track campus complaints' },
  { role: 'STAFF', title: 'Department Staff', description: 'Manage assigned complaints' },
  { role: 'ADMIN', title: 'Administrator', description: 'Manage CampusPulse' },
]

const dashboardForRole = {
  STUDENT: '/student/dashboard',
  STAFF: '/staff/dashboard',
  ADMIN: '/admin/dashboard',
}

function getGoogleState() {
  window.campuspulseGoogleState ??= { clientId: null, credentialHandler: null }
  return window.campuspulseGoogleState
}

export default function Login() {
  const [portal, setPortal] = useState('STUDENT')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [googleLoading, setGoogleLoading] = useState(false)
  const googleButton = useRef(null)
  const { login, googleLogin, isMock } = useAuth()
  const navigate = useNavigate()
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(schema) })

  const completeSignIn = useCallback((user) => {
    const destination = dashboardForRole[user.role]
    if (!destination) throw new Error('The account has an unsupported role.')
    const selectedPortal = portals.find((item) => item.role === portal)
    if (user.role !== portal) {
      toast(`This account is registered for the ${user.role.toLowerCase()} portal. Redirecting you there.`)
    } else {
      toast.success(`Signed in to the ${selectedPortal.title} portal`)
    }
    navigate(destination, { replace: true })
  }, [navigate, portal])

  const onSubmit = async (values) => {
    setLoading(true)
    try {
      completeSignIn(await login(values, portal))
    } catch (error) {
      toast.error(apiErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }

  const onGoogleCredential = useCallback(async (response) => {
    if (!response.credential) {
      toast.error('Google sign-in did not return a credential.')
      return
    }
    setGoogleLoading(true)
    try {
      completeSignIn(await googleLogin(response.credential))
    } catch (error) {
      toast.error(apiErrorMessage(error))
    } finally {
      setGoogleLoading(false)
    }
  }, [completeSignIn, googleLogin])

  useEffect(() => {
    const state = getGoogleState()
    state.credentialHandler = onGoogleCredential
    return () => {
      if (state.credentialHandler === onGoogleCredential) {
        state.credentialHandler = null
      }
    }
  }, [onGoogleCredential])

  const renderGoogleButton = useCallback(() => {
    if (!googleButton.current || !window.google?.accounts?.id) return
    const state = getGoogleState()
    if (state.clientId !== clientId) {
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: (response) => getGoogleState().credentialHandler?.(response),
      })
      state.clientId = clientId
    }
    window.google.accounts.id.renderButton(googleButton.current, {
      type: 'standard',
      theme: 'outline',
      size: 'large',
      text: 'continue_with',
      shape: 'rectangular',
      width: Math.min(354, googleButton.current.clientWidth),
    })
  }, [clientId])

  useEffect(() => {
    if (!clientId) return undefined

    const scriptId = 'google-identity-services'
    let script = document.getElementById(scriptId)
    const onLoad = () => renderGoogleButton()
    const onError = () => toast.error('Google sign-in could not be loaded.')

    if (window.google?.accounts?.id) {
      renderGoogleButton()
      return undefined
    }
    if (!script) {
      script = document.createElement('script')
      script.id = scriptId
      script.src = 'https://accounts.google.com/gsi/client'
      script.async = true
      script.defer = true
      document.head.appendChild(script)
    }
    script.addEventListener('load', onLoad)
    script.addEventListener('error', onError)
    return () => {
      script.removeEventListener('load', onLoad)
      script.removeEventListener('error', onError)
    }
  }, [clientId, renderGoogleButton])

  const selectedPortal = portals.find((item) => item.role === portal)

  return (
    <main className="auth-page">
      <section className="auth-card">
        <div className="auth-icon"><LockKeyhole /></div>
        <h1>{selectedPortal.title} login</h1>
        <p>{selectedPortal.description}. Sign in to your CampusPulse workspace.</p>
        {isMock && <div className="mock-login-tip">Development demo mode: choose a portal and enter any valid email and password.</div>}

        <div className="portal-selector" role="tablist" aria-label="Choose your login portal">
          {portals.map((item) => (
            <button
              key={item.role}
              type="button"
              role="tab"
              aria-selected={portal === item.role}
              className={portal === item.role ? 'portal-option active' : 'portal-option'}
              onClick={() => setPortal(item.role)}
            >
              {item.title}
            </button>
          ))}
        </div>

        <form onSubmit={handleSubmit(onSubmit)}>
          <label>{portal === 'STAFF' ? 'Official department email' : portal === 'ADMIN' ? 'Authorized administrator email' : 'Student email'}
            <input type="email" placeholder="you@college.edu" autoComplete="email" {...register('email')} />
          </label>
          {errors.email && <span className="field-error">{errors.email.message}</span>}
          <label>Password
            <div className="password-field">
              <input type={showPassword ? 'text' : 'password'} placeholder="Enter password" autoComplete="current-password" {...register('password')} />
              <button type="button" onClick={() => setShowPassword(!showPassword)} aria-label={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <EyeOff /> : <Eye />}</button>
            </div>
          </label>
          {errors.password && <span className="field-error">{errors.password.message}</span>}
          <div className="form-options">
            <span />
            <Link to="/forgot-password">Forgot password?</Link>
          </div>
          <button className="button button-primary button-full" disabled={loading}>
            {loading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>

        <div className="login-divider"><span>or</span></div>
        {clientId
          ? <div className="google-login-wrap" aria-busy={googleLoading}>
            <div ref={googleButton} className={googleLoading ? 'google-button-loading' : ''} />
            {googleLoading && <span className="google-loading-message">Signing in with Google...</span>}
          </div>
          : <p className="google-not-configured">Google sign-in is unavailable until VITE_GOOGLE_CLIENT_ID is configured.</p>}

        {portal === 'STUDENT'
          ? <p className="auth-switch">New student? <Link to="/register">Create an account</Link></p>
          : <p className="auth-switch">{portal === 'STAFF'
            ? 'Staff accounts must be created or invited by an administrator.'
            : 'Administrator access is limited to provisioned accounts.'}</p>}
      </section>
    </main>
  )
}
