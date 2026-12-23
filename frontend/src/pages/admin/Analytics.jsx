import { ResponsiveContainer, BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip } from 'recharts'
import { useEffect, useState } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'

export default function Analytics() {
  const { isMock } = useAuth()
  const [data, setData] = useState({ complaints_by_category: {}, average_resolution_time_hours: null, overdue_complaints: 0, total_complaints: 0 })
  const [dashboard, setDashboard] = useState({ resolved_complaints: 0, student_satisfaction: null })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isMock) {
      setData({
        complaints_by_category: { CLASSROOM: 1, WIFI_NETWORK: 1, WATER_SUPPLY: 1, ELECTRICITY: 1 },
        average_resolution_time_hours: 18,
        overdue_complaints: 1,
        total_complaints: 4,
      })
      setDashboard({ resolved_complaints: 1, student_satisfaction: 4.4 })
      setLoading(false)
      return
    }
    Promise.all([adminService.analytics(), adminService.dashboard()])
      .then(([analyticsResponse, dashboardResponse]) => {
        setData(analyticsResponse.data.data || {})
        setDashboard(dashboardResponse.data.data || {})
      })
      .catch((requestError) => setError(requestError.response?.data?.message || 'Could not load analytics'))
      .finally(() => setLoading(false))
  }, [isMock])

  const categoryData = Object.entries(data.complaints_by_category || {}).map(([name, value]) => ({
    name: name.replaceAll('_', ' '),
    value,
  }))
  const resolutionRate = data.total_complaints
    ? Math.round((dashboard.resolved_complaints / data.total_complaints) * 100)
    : 0

  return <div className="page"><div className="page-heading"><div><span>Reporting</span><h1>Analytics</h1><p>Service trends and resolution performance.</p></div><div className="date-filter"><input type="date"/><input type="date"/></div></div>
    {loading && <div className="empty-state"><strong>Loading analytics...</strong></div>}
    {!loading && error && <div className="empty-state"><strong>Unable to load analytics</strong><p>{error}</p></div>}
    {!loading && !error && <>
      <div className="kpi-grid"><div className="kpi-card"><div><p>Resolution rate</p><strong>{resolutionRate}%</strong></div></div><div className="kpi-card"><div><p>Average resolution</p><strong>{data.average_resolution_time_hours == null ? '—' : `${data.average_resolution_time_hours}h`}</strong></div></div><div className="kpi-card"><div><p>Overdue</p><strong>{data.overdue_complaints || 0}</strong></div></div><div className="kpi-card"><div><p>Satisfaction</p><strong>{dashboard.student_satisfaction == null ? '—' : `${dashboard.student_satisfaction}/5`}</strong></div></div></div>
      <section className="panel"><h2>Complaints by category</h2>{categoryData.length ? <div className="chart"><ResponsiveContainer width="100%" height="100%"><BarChart data={categoryData}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="name"/><YAxis/><Tooltip/><Bar dataKey="value" fill="#4f46e5" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer></div> : <div className="empty-state"><strong>No complaint data</strong></div>}</section>
    </>}
  </div>
}
