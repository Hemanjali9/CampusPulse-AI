import { useEffect, useState } from 'react'
import { AlertCircle, CheckCircle2, Clock3, Plus, TicketCheck } from 'lucide-react'
import { Link } from 'react-router-dom'
import KpiCard from '../../components/KpiCard'
import ComplaintTable from '../../components/ComplaintTable'
import { useAuth } from '../../contexts/AuthContext'
import { studentService } from '../../services/studentService'
import { mockComplaints } from '../../mock/mockData'

export default function StudentDashboard() {
  const { isMock } = useAuth()
  const [data, setData] = useState({ total: 0, pending: 0, resolved: 0 })
  const [complaints, setComplaints] = useState([])

  useEffect(() => {
    if (isMock) {
      setData({ total: 4, pending: 3, resolved: 1 })
      setComplaints(mockComplaints.slice(0, 3))
      return
    }
    studentService.dashboard().then((response) => setData(response.data.data)).catch(() => setData({ total: 0, pending: 0, resolved: 0 }))
    studentService.complaints().then((response) => setComplaints(response.data.data?.complaints || [])).catch(() => setComplaints([]))
  }, [isMock])

  return (
    <div className="page">
      <div className="page-heading"><div><span>Student portal</span><h1>Good morning</h1><p>Here is the latest status of your campus reports.</p></div><Link className="button button-primary" to="/student/submit-complaint"><Plus size={17}/> Submit complaint</Link></div>
      <div className="kpi-grid">
        <KpiCard icon={TicketCheck} label="Total complaints" value={data.total} detail="All submitted reports" />
        <KpiCard icon={Clock3} label="Submitted" value={data.pending} detail="Awaiting resolution" tone="amber" />
        <KpiCard icon={AlertCircle} label="In progress" value={2} detail="Active assignments" tone="orange" />
        <KpiCard icon={CheckCircle2} label="Resolved" value={data.resolved} detail="Ready for confirmation" tone="green" />
      </div>
      <section className="panel">
        <div className="panel-heading"><div><h2>Recent complaints</h2><p>Latest updates across your reports</p></div><Link to="/student/my-complaints">View all</Link></div>
        <ComplaintTable complaints={complaints} />
      </section>
    </div>
  )
}
