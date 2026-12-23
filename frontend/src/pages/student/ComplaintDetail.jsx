import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Bot, MapPin, RotateCcw, Star } from 'lucide-react'
import toast from 'react-hot-toast'
import StatusBadge from '../../components/StatusBadge'
import { useAuth } from '../../contexts/AuthContext'
import { complaintService } from '../../services/complaintService'
import { studentService } from '../../services/studentService'
import { mockComplaints } from '../../mock/mockData'

export default function StudentComplaintDetail() {
  const { id } = useParams()
  const { isMock } = useAuth()
  const [complaint, setComplaint] = useState(null)
  const [history, setHistory] = useState([])
  const [rating, setRating] = useState(5)
  const [comment, setComment] = useState('')

  useEffect(() => {
    if (isMock) {
      const item = mockComplaints.find((entry) => entry.id === id) || mockComplaints[0]
      setComplaint(item)
      setHistory([
        { status: 'SUBMITTED', changed_at: item.created_at, reason: 'Complaint submitted' },
        { status: item.status, changed_at: item.updated_at, reason: 'Latest status update' },
      ])
      return
    }
    Promise.all([complaintService.get(id), complaintService.history(id)])
      .then(([detail, statusHistory]) => {
        setComplaint(detail.data.data?.complaint)
        setHistory(statusHistory.data.data?.history || [])
      }).catch(() => setComplaint(null))
  }, [id, isMock])

  const submitFeedback = async () => {
    if (isMock) { toast.success('Demo feedback recorded'); return }
    try { await studentService.feedback(id, { rating, comment }); toast.success('Feedback submitted') }
    catch (error) { toast.error(error.response?.data?.message || 'Could not submit feedback') }
  }

  const confirmResolution = async () => {
    if (isMock) { toast.success('Demo resolution confirmed'); return }
    try { await studentService.confirmResolution(id); toast.success('Resolution confirmed') }
    catch (error) { toast.error(error.response?.data?.message || 'Could not confirm resolution') }
  }

  const reopenComplaint = async () => {
    if (isMock) {
      setComplaint((current) => current ? { ...current, status: 'REOPENED' } : current)
      toast.success('Demo complaint reopened')
      return
    }
    try {
      const response = await complaintService.reopen(id, { reason: 'Reopened by student' })
      setComplaint(response.data.data?.complaint || { ...complaint, status: 'REOPENED' })
      toast.success('Complaint reopened')
    } catch (error) {
      toast.error(error.response?.data?.message || 'Could not reopen complaint')
    }
  }

  if (!complaint) return <div className="page"><div className="empty-state"><strong>Complaint unavailable</strong><p>It may have been removed or you may not have access.</p></div></div>

  return (
    <div className="page detail-layout">
      <div className="detail-main">
        <div className="page-heading detail-heading"><div><span>{complaint.id}</span><h1>{complaint.title}</h1></div><div className="badge-row"><StatusBadge status={complaint.priority}/><StatusBadge status={complaint.status}/></div></div>
        <section className="panel"><h2>Complaint description</h2><p className="detail-description">{complaint.description}</p>
          <div className="detail-facts"><div><MapPin/><span>Location<strong>{complaint.campus_building || 'Not specified'}</strong></span></div><div><span>Category<strong>{complaint.category.replaceAll('_',' ')}</strong></span></div><div><span>Department<strong>{complaint.assigned_department || 'Unassigned'}</strong></span></div></div>
        </section>
        {complaint.status === 'RESOLVED' && <section className="panel"><h2>Confirm resolution</h2><p>Tell us whether this issue has been resolved satisfactorily.</p><button className="button button-primary" onClick={confirmResolution}>Confirm resolution</button><div className="feedback-row"><label>Rating</label><div>{[1,2,3,4,5].map((value) => <button key={value} className={value <= rating ? 'star-active' : ''} onClick={() => setRating(value)} aria-label={`${value} stars`}><Star /></button>)}</div><textarea value={comment} onChange={(event) => setComment(event.target.value)} placeholder="Optional feedback" /><button className="button button-secondary" onClick={submitFeedback}>Submit feedback</button></div></section>}
        {['RESOLVED','CLOSED'].includes(complaint.status) && <button className="button button-secondary" onClick={reopenComplaint}><RotateCcw size={16}/> Reopen complaint</button>}
      </div>
      <aside className="detail-sidebar">
        <section className="panel"><h2>Status history</h2><div className="timeline">{history.map((item, index) => <div key={`${item.status}-${index}`}><span/><div><strong>{item.status.replaceAll('_',' ')}</strong><small>{item.reason}</small><time>{new Date(item.changed_at).toLocaleString()}</time></div></div>)}</div></section>
        <section className="panel ai-panel"><div className="panel-title-icon"><Bot/><h2>AI analysis</h2></div><p>Classification and priority recommendations are advisory and may be reviewed by staff or administrators.</p>{complaint.priority && <div><small>Recommended priority</small><StatusBadge status={complaint.priority}/></div>}</section>
      </aside>
    </div>
  )
}
