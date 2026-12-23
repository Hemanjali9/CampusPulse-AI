import { useAuth } from '../../contexts/AuthContext'
import { authService } from '../../services/authService'
import toast from 'react-hot-toast'

export default function StudentProfile() {
  const { user, isMock } = useAuth()

  const changePassword = async (event) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    if (isMock) { toast.success('Demo password change accepted'); return }
    try {
      await authService.changePassword({
        current_password: form.get('current'),
        new_password: form.get('new'),
      })
      toast.success('Password changed')
      event.target.reset()
    } catch (error) {
      toast.error(error.response?.data?.message || 'Could not change password')
    }
  }

  return (
    <div className="page narrow-page">
      <div className="page-heading"><div><span>Account</span><h1>Student profile</h1></div></div>
      <section className="panel profile-panel"><div className="profile-identity"><span className="avatar large-avatar">{user.full_name?.[0]}</span><div><h2>{user.full_name}</h2><p>{user.role}</p></div></div><div className="profile-grid"><div><small>Student ID</small><strong>{user.student_id || 'STU-DEMO'}</strong></div><div><small>Email</small><strong>{user.email}</strong></div><div><small>Department</small><strong>{user.department || 'Not specified'}</strong></div><div><small>Academic year</small><strong>{user.year_of_study || 'Year 2'}</strong></div></div></section>
      <section className="panel form-panel"><h2>Change password</h2><form onSubmit={changePassword}><div className="form-grid"><label>Current password<input name="current" type="password" required /></label><label>New password<input name="new" type="password" minLength="8" required /></label></div><div className="form-actions"><button className="button button-primary">Update password</button></div></form></section>
    </div>
  )
}
