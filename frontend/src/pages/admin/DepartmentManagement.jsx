import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'
import { mockDepartments } from '../../mock/mockData'

export default function DepartmentManagement() {
  const { isMock } = useAuth()
  const [departments, setDepartments] = useState([])
  const [showForm, setShowForm] = useState(false)

  useEffect(() => {
    if (isMock) { setDepartments(mockDepartments); return }
    adminService.departments().then((response) => setDepartments(response.data.data?.departments || [])).catch(() => setDepartments([]))
  }, [isMock])

  const create = async (event) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const payload = { name: form.get('name'), description: form.get('description') }
    if (isMock) {
      setDepartments((current) => [...current, { id: `DEP-${current.length+1}`, ...payload, active: true, staff: 0, complaints: 0 }])
      toast.success('Demo department created')
      setShowForm(false)
      return
    }
    try { await adminService.createDepartment(payload); toast.success('Department created'); setShowForm(false) }
    catch (error) { toast.error(error.response?.data?.message || 'Could not create department') }
  }

  return <div className="page"><div className="page-heading"><div><span>Organization</span><h1>Departments</h1><p>Manage responsibility groups and their operational capacity.</p></div><button className="button button-primary" onClick={() => setShowForm(!showForm)}>Add department</button></div>
    {showForm && <form className="panel form-panel" onSubmit={create}><div className="form-grid"><label>Department name<input name="name" required /></label><label>Description<input name="description" /></label></div><div className="form-actions"><button type="button" className="button button-secondary" onClick={() => setShowForm(false)}>Cancel</button><button className="button button-primary">Create department</button></div></form>}
    <div className="department-grid">{departments.map((department) => <article className="panel department-card" key={department.id}><div><span className="department-icon">{department.name[0]}</span><span className="badge badge-green">Active</span></div><h2>{department.name}</h2><p>{department.description || 'Campus operational department'}</p><div className="department-stats"><span><strong>{department.staff || 0}</strong> Staff</span><span><strong>{department.complaints || 0}</strong> Complaints</span></div></article>)}</div>
  </div>
}
