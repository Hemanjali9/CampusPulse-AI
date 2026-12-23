import { AlertTriangle, CheckCircle2, Clock3, Inbox } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'
import KpiCard from '../../components/KpiCard'
import ComplaintTable from '../../components/ComplaintTable'
import { mockComplaints } from '../../mock/mockData'
import { useAuth } from '../../contexts/AuthContext'
import { staffService } from '../../services/staffService'

export default function StaffDashboard() {
  const { isMock } = useAuth()
  const [complaints, setComplaints] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isMock) {
      setComplaints(mockComplaints)
      setLoading(false)
      return
    }
    staffService.assigned()
      .then((response) => setComplaints(response.data.data?.complaints || []))
      .catch((requestError) => setError(requestError.response?.data?.message || 'Could not load assigned complaints'))
      .finally(() => setLoading(false))
  }, [isMock])

  const assigned = complaints.length
  const newAssignments = complaints.filter((item) => item.status === 'ASSIGNED').length
  const inProgress = complaints.filter((item) => item.status === 'IN_PROGRESS').length
  const resolved = complaints.filter((item) => item.status === 'RESOLVED').length

  return (
    <div className="page">
      <div className="page-heading"><div><span>Department staff</span><h1>Work dashboard</h1><p>Prioritize assignments and keep resolutions moving.</p></div><Link className="button button-primary" to="/staff/assigned-complaints">View assignments</Link></div>
      <div className="kpi-grid">
        <KpiCard icon={Inbox} label="Assigned" value={loading ? '—' : assigned} detail="All active tasks" />
        <KpiCard icon={AlertTriangle} label="New assignments" value={loading ? '—' : newAssignments} detail="Awaiting acceptance" tone="orange" />
        <KpiCard icon={Clock3} label="In progress" value={loading ? '—' : inProgress} detail="Currently active" tone="amber" />
        <KpiCard icon={CheckCircle2} label="Resolved" value={loading ? '—' : resolved} detail="Resolved assignments" tone="green" />
      </div>
      <section className="panel"><div className="panel-heading"><div><h2>Recent assignments</h2><p>Highest priority work in your queue</p></div><Link to="/staff/assigned-complaints">View all</Link></div>
        {loading && <div className="empty-state"><strong>Loading assignments...</strong></div>}
        {!loading && error && <div className="empty-state"><strong>Unable to load assignments</strong><p>{error}</p></div>}
        {!loading && !error && <ComplaintTable complaints={complaints.slice(0, 5)} basePath="/staff/complaints" />}
      </section>
    </div>
  )
}
