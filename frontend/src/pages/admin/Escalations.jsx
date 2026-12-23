import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'
import StatusBadge from '../../components/StatusBadge'
import { mockComplaints } from '../../mock/mockData'

export default function Escalations() {
  const { isMock } = useAuth()
  const [items, setItems] = useState([])

  useEffect(() => {
    if (isMock) { setItems(mockComplaints.filter((item) => item.priority === 'CRITICAL' || item.priority === 'HIGH')); return }
    adminService.escalations().then((response) => setItems(response.data.data?.escalations || [])).catch(() => setItems([]))
  }, [isMock])

  const resolve = async (complaintId) => {
    if (!isMock) await adminService.resolveEscalation(complaintId).catch(() => null)
    setItems((current) => current.filter((item) => (item.complaint_id || item.id) !== complaintId))
    toast.success('Escalation resolved')
  }

  return <div className="page"><div className="page-heading"><div><span>Service risk</span><h1>Escalations</h1><p>Critical alerts and SLA overdue complaints.</p></div></div><section className="panel"><div className="table-wrap"><table><thead><tr><th>Complaint</th><th>Priority</th><th>Status</th><th>Reason</th><th>Action</th></tr></thead><tbody>{items.map((item, index) => { const complaint = mockComplaints.find((entry) => entry.id === item.complaint_id) || item; const id = item.complaint_id || item.id || `ESC-${index}`; return <tr key={id}><td><b>{id}</b></td><td><StatusBadge status={complaint.priority || 'HIGH'}/></td><td><StatusBadge status={complaint.status || 'UNDER_REVIEW'}/></td><td>{item.reason || 'Response SLA exceeded'}</td><td><button className="button button-secondary button-small" onClick={() => resolve(id)}>Resolve</button></td></tr> })}</tbody></table></div></section></div>
}
