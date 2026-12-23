import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { MapPin } from 'lucide-react'
import StatusBadge from '../../components/StatusBadge'
import { useAuth } from '../../contexts/AuthContext'
import { complaintService } from '../../services/complaintService'
import { staffService } from '../../services/staffService'
import { mockComplaints } from '../../mock/mockData'

export default function StaffComplaintDetail() {
  const { id } = useParams()
  const { isMock } = useAuth()
  const [complaint, setComplaint] = useState(null)
  const [reason, setReason] = useState('')
  const [proofFile, setProofFile] = useState(null)
  const [actionLoading, setActionLoading] = useState(false)

  useEffect(() => {
    if (isMock) { setComplaint(mockComplaints.find((item) => item.id === id) || mockComplaints[0]); return }
    complaintService.get(id).then((response) => setComplaint(response.data.data?.complaint)).catch(() => setComplaint(null))
  }, [id, isMock])

  const runAction = async (action) => {
    if (isMock) { toast.success(`Demo action: ${action}`); return }
    setActionLoading(true)
    try {
      if (action === 'accept') await staffService.accept(id)
      if (action === 'reject') await staffService.reject(id, { reason })
      if (action === 'progress') await staffService.updateStatus(id, { status: 'IN_PROGRESS', reason: 'Work has started' })
      if (action === 'resolve') await staffService.resolution(id, { resolution_notes: 'Issue inspected and resolved.' })
      if (action === 'proof') {
        if (!proofFile) {
          toast.error('Select a resolution proof file')
          return
        }
        const formData = new FormData()
        formData.append('file', proofFile)
        await staffService.proof(id, formData)
      }
      toast.success(`Assignment ${action === 'resolve' ? 'resolved' : action === 'reject' ? 'rejected' : 'updated'}`)
    } catch (error) { toast.error(error.response?.data?.message || 'Action could not be completed') }
    finally { setActionLoading(false) }
  }

  if (!complaint) return <div className="page"><div className="empty-state"><strong>Complaint unavailable</strong></div></div>
  return (
    <div className="page detail-layout">
      <div className="detail-main"><div className="page-heading detail-heading"><div><span>{complaint.id}</span><h1>{complaint.title}</h1></div><div className="badge-row"><StatusBadge status={complaint.priority}/><StatusBadge status={complaint.status}/></div></div>
        <section className="panel"><h2>Reported issue</h2><p className="detail-description">{complaint.description}</p><div className="detail-facts"><div><MapPin/><span>Location<strong>{complaint.campus_building}</strong></span></div><div><span>Category<strong>{complaint.category.replaceAll('_',' ')}</strong></span></div></div></section>
        <section className="panel form-panel"><h2>Update work</h2><div className="action-row"><button className="button button-primary" onClick={() => runAction('accept')}>Accept assignment</button><button className="button button-secondary" onClick={() => runAction('progress')}>Move to in progress</button><button className="button button-success" onClick={() => runAction('resolve')}>Submit resolution</button></div><label>Mandatory rejection reason<textarea value={reason} onChange={(event) => setReason(event.target.value)} placeholder="Explain why this assignment cannot be accepted." /><button type="button" className="button button-danger" onClick={() => reason ? runAction('reject') : toast.error('A rejection reason is required')}>Reject assignment</button></label></section>
        <section className="panel form-panel"><h2>Resolution proof</h2><label>Proof file<input type="file" accept=".jpg,.jpeg,.png,.pdf" onChange={(event) => setProofFile(event.target.files?.[0] || null)} /></label><button type="button" className="button button-secondary" disabled={actionLoading} onClick={() => runAction('proof')}>Upload proof</button></section>
      </div>
      <aside className="detail-sidebar"><section className="panel"><h2>SLA overview</h2><p>Priority: <StatusBadge status={complaint.priority}/></p><p>Status: <StatusBadge status={complaint.status}/></p></section></aside>
    </div>
  )
}
