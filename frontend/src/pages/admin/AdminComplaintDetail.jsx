import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import StatusBadge from '../../components/StatusBadge'
import { useAuth } from '../../contexts/AuthContext'
import { complaintService } from '../../services/complaintService'
import { adminService } from '../../services/adminService'
import { mockComplaints, mockDepartments } from '../../mock/mockData'

export default function AdminComplaintDetail() {
  const { id } = useParams()
  const { isMock } = useAuth()
  const [complaint, setComplaint] = useState(null)
  const [department, setDepartment] = useState('')

  useEffect(() => {
    if (isMock) { setComplaint(mockComplaints.find((item) => item.id === id) || mockComplaints[0]); return }
    complaintService.get(id).then((response) => setComplaint(response.data.data?.complaint)).catch(() => setComplaint(null))
  }, [id, isMock])

  const assign = async () => {
    if (!department) { toast.error('Select a department'); return }
    if (isMock) { toast.success('Demo assignment recorded'); return }
    try { await adminService.assign(id, { department_id: department }); toast.success('Complaint assigned') }
    catch (error) { toast.error(error.response?.data?.message || 'Could not assign complaint') }
  }

  if (!complaint) return <div className="page"><div className="empty-state"><strong>Complaint unavailable</strong></div></div>
  return <div className="page detail-layout"><div className="detail-main"><div className="page-heading detail-heading"><div><span>{complaint.id}</span><h1>{complaint.title}</h1></div><div className="badge-row"><StatusBadge status={complaint.priority}/><StatusBadge status={complaint.status}/></div></div><section className="panel"><h2>Reported issue</h2><p className="detail-description">{complaint.description}</p><div className="detail-facts"><div><span>Location<strong>{complaint.campus_building}</strong></span></div><div><span>Category<strong>{complaint.category.replaceAll('_',' ')}</strong></span></div><div><span>Department<strong>{complaint.assigned_department || 'Unassigned'}</strong></span></div></div></section><section className="panel ai-panel"><h2>AI recommendation</h2><p><b>Classification:</b> {complaint.category.replaceAll('_',' ')}</p><p><b>Priority recommendation:</b> {complaint.priority}</p><p><b>Duplicate review:</b> Administrator confirmation required</p><small>AI recommendations are advisory and are not confirmed decisions.</small></section></div><aside className="detail-sidebar"><section className="panel"><h2>Assignment</h2><label>Department<select value={department} onChange={(event) => setDepartment(event.target.value)}><option value="">Select department</option>{mockDepartments.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label><button className="button button-primary button-full" onClick={assign}>Assign complaint</button></section></aside></div>
}
