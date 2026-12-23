import { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, Clock3, TicketCheck, Users } from 'lucide-react'
import { BarChart, Bar, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis, PieChart, Pie, Cell } from 'recharts'
import KpiCard from '../../components/KpiCard'
import ComplaintTable from '../../components/ComplaintTable'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'
import { mockComplaints } from '../../mock/mockData'

export default function AdminDashboard() {
  const { isMock } = useAuth()
  const [dashboard, setDashboard] = useState({ total_complaints: 0, pending_complaints: 0, resolved_complaints: 0, critical_complaints: 0 })
  const [complaints, setComplaints] = useState([])
  const [analytics, setAnalytics] = useState({ complaints_by_category: {}, overdue_complaints: 0 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isMock) {
      setDashboard({ total_complaints: 4, pending_complaints: 3, resolved_complaints: 1, critical_complaints: 1 })
      setComplaints(mockComplaints)
      setAnalytics({ complaints_by_category: { CLASSROOM: 1, WIFI_NETWORK: 1, WATER_SUPPLY: 1, ELECTRICITY: 1 }, overdue_complaints: 1 })
      setLoading(false)
      return
    }
    Promise.all([
      adminService.dashboard(),
      adminService.complaints(),
      adminService.analytics(),
    ])
      .then(([dashboardResponse, complaintsResponse, analyticsResponse]) => {
        setDashboard(dashboardResponse.data.data || {})
        setComplaints(complaintsResponse.data.data?.complaints || [])
        setAnalytics(analyticsResponse.data.data || {})
      })
      .catch((requestError) => setError(requestError.response?.data?.message || 'Could not load admin dashboard'))
      .finally(() => setLoading(false))
  }, [isMock])

  const categoryData = Object.entries(analytics.complaints_by_category || {}).map(([name, value]) => ({
    name: name.replaceAll('_', ' '),
    value,
  }))
  const colors = ['#4f46e5','#06b6d4','#f59e0b','#ef4444','#94a3b8']

  return (
    <div className="page">
      <div className="page-heading"><div><span>Administration</span><h1>Campus overview</h1><p>Monitor issues, capacity and service-level risk.</p></div></div>
      {loading && <div className="empty-state"><strong>Loading campus overview...</strong></div>}
      {!loading && error && <div className="empty-state"><strong>Unable to load dashboard</strong><p>{error}</p></div>}
      <div className="kpi-grid kpi-grid-five">
        <KpiCard icon={TicketCheck} label="Total complaints" value={dashboard.total_complaints} />
        <KpiCard icon={AlertTriangle} label="Critical" value={dashboard.critical_complaints} tone="red" />
        <KpiCard icon={Clock3} label="Pending" value={dashboard.pending_complaints} tone="amber" />
        <KpiCard icon={CheckCircle2} label="Resolved" value={dashboard.resolved_complaints} tone="green" />
        <KpiCard icon={Users} label="Overdue" value={loading ? '—' : analytics.overdue_complaints || 0} tone="orange" />
      </div>
      <div className="chart-grid">
        <section className="panel"><div className="panel-heading"><div><h2>Complaints by category</h2><p>Distribution from backend records</p></div></div><div className="chart"><ResponsiveContainer width="100%" height="100%"><BarChart data={categoryData}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="name"/><YAxis/><Tooltip/><Bar dataKey="value" fill="#4f46e5" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer></div></section>
        <section className="panel"><div className="panel-heading"><div><h2>Complaints by category</h2><p>Current report distribution</p></div></div><div className="chart chart-small"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={categoryData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={82} paddingAngle={3}>{categoryData.map((_, index) => <Cell key={index} fill={colors[index]}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer></div></section>
      </div>
      <section className="panel"><div className="panel-heading"><div><h2>Recent complaints</h2><p>Latest activity across the campus</p></div></div><ComplaintTable complaints={complaints.slice(0, 5)} basePath="/admin/complaints" /></section>
    </div>
  )
}
