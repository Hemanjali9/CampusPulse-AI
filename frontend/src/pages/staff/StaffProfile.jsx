import { useAuth } from '../../contexts/AuthContext'

export default function StaffProfile() {
  const { user } = useAuth()
  return <div className="page narrow-page"><div className="page-heading"><div><span>Account</span><h1>Staff profile</h1></div></div><section className="panel profile-panel"><div className="profile-identity"><span className="avatar large-avatar">{user.full_name?.[0]}</span><div><h2>{user.full_name}</h2><p>Department staff</p></div></div><div className="profile-grid"><div><small>Email</small><strong>{user.email}</strong></div><div><small>Department</small><strong>{user.department}</strong></div><div><small>Status</small><strong>Active</strong></div></div></section></div>
}
