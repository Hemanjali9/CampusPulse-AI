import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import StatusBadge from '../../components/StatusBadge'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'
import { mockUsers } from '../../mock/mockData'

export default function UserManagement() {
  const { isMock } = useAuth()
  const [users, setUsers] = useState([])

  useEffect(() => {
    if (isMock) { setUsers(mockUsers); return }
    adminService.users().then((response) => setUsers(response.data.data?.users || [])).catch(() => setUsers([]))
  }, [isMock])

  const toggleStatus = async (id, status) => {
    if (!isMock) await adminService.updateUserStatus(id, { status: status === 'ACTIVE' ? 'INACTIVE' : 'ACTIVE' }).catch(() => null)
    setUsers((current) => current.map((user) => user.id === id ? { ...user, status: status === 'ACTIVE' ? 'INACTIVE' : 'ACTIVE' } : user))
    toast.success('Account status updated')
  }

  return <div className="page"><div className="page-heading"><div><span>Access</span><h1>User management</h1><p>Review and activate campus accounts.</p></div></div><section className="panel"><div className="filter-bar"><input placeholder="Search users..." /><select><option>All roles</option><option>STUDENT</option><option>STAFF</option><option>ADMIN</option></select></div><div className="table-wrap"><table><thead><tr><th>User</th><th>Role</th><th>Status</th><th>Action</th></tr></thead><tbody>{users.map((user) => <tr key={user.id}><td><b>{user.full_name}</b><span className="cell-secondary">{user.email}</span></td><td>{user.role}</td><td><StatusBadge status={user.status}/></td><td><button className="button button-secondary button-small" onClick={() => toggleStatus(user.id, user.status)}>{user.status === 'ACTIVE' ? 'Deactivate' : 'Activate'}</button></td></tr>)}</tbody></table></div></section></div>
}
