import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'
import { mockUsers, mockDepartments } from '../../mock/mockData'

export default function StaffManagement() {
  const { isMock } = useAuth()
  const [staff, setStaff] = useState([])
  const [showForm, setShowForm] = useState(false)

  useEffect(() => {
    if (isMock) { setStaff(mockUsers.filter((user) => user.role === 'STAFF')); return }
    adminService.users({ role: 'STAFF' }).then((response) => setStaff(response.data.data?.users || [])).catch(() => setStaff([]))
  }, [isMock])

  const create = async (event) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const payload = Object.fromEntries(form)
    if (isMock) {
      setStaff((current) => [...current, { id: `USR-${current.length+1}`, full_name: payload.full_name, email: payload.email, role: 'STAFF', status: 'ACTIVE' }])
      toast.success('Demo staff account created')
      setShowForm(false)
      return
    }
    try {
      await adminService.createStaff(payload)
      toast.success('Staff account created')
      setShowForm(false)
    } catch (error) { toast.error(error.response?.data?.message || 'Could not create staff') }
  }

  return <div className="page"><div className="page-heading"><div><span>Staff directory</span><h1>Department staff</h1><p>Create authorized staff accounts and monitor their availability.</p></div><button className="button button-primary" onClick={() => setShowForm(!showForm)}>Add staff</button></div>
    {showForm && <form className="panel form-panel" onSubmit={create}><div className="form-grid"><label>Full name<input name="full_name" required /></label><label>Email<input name="email" type="email" required /></label><label>Employee ID<input name="employee_id" required /></label><label>Department<select name="department_id" required>{mockDepartments.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label><label>Designation<input name="designation" required /></label><label>Password<input name="password" type="password" minLength="8" required /></label></div><div className="form-actions"><button type="button" className="button button-secondary" onClick={() => setShowForm(false)}>Cancel</button><button className="button button-primary">Create staff</button></div></form>}
    <section className="panel"><div className="table-wrap"><table><thead><tr><th>Staff member</th><th>Department</th><th>Designation</th><th>Status</th></tr></thead><tbody>{staff.map((item) => <tr key={item.id}><td><b>{item.full_name}</b><span className="cell-secondary">{item.email}</span></td><td>General Department</td><td>Department staff</td><td><span className="badge badge-green">Active</span></td></tr>)}</tbody></table></div></section>
  </div>
}
