import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export function ProtectedRoute({ allowedRoles }) {
  const { isAuthenticated, user, ready } = useAuth()
  const location = useLocation()
  if (!ready) return <div className="route-loading">Checking your session...</div>
  if (!isAuthenticated) return <Navigate to="/login" replace state={{ from: location }} />
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to={`/${user.role.toLowerCase()}/dashboard`} replace />
  }
  return <Outlet />
}
