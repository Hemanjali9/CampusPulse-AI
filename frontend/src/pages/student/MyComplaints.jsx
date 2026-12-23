import { useEffect, useMemo, useState } from 'react'
import ComplaintTable from '../../components/ComplaintTable'
import { useAuth } from '../../contexts/AuthContext'
import { studentService } from '../../services/studentService'
import { mockComplaints } from '../../mock/mockData'

export default function MyComplaints() {
  const { isMock } = useAuth()
  const [complaints, setComplaints] = useState([])
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')

  useEffect(() => {
    if (isMock) { setComplaints(mockComplaints); return }
    studentService.complaints().then((response) => setComplaints(response.data.data?.complaints || [])).catch(() => setComplaints([]))
  }, [isMock])

  const filtered = useMemo(() => complaints.filter((item) =>
    (!status || item.status === status) &&
    (!search || `${item.title} ${item.id}`.toLowerCase().includes(search.toLowerCase()))
  ), [complaints, search, status])

  return (
    <div className="page">
      <div className="page-heading"><div><span>My reports</span><h1>My complaints</h1><p>Search, filter and track every report you have submitted.</p></div></div>
      <section className="panel">
        <div className="filter-bar">
          <input placeholder="Search complaints..." value={search} onChange={(event) => setSearch(event.target.value)} />
          <select value={status} onChange={(event) => setStatus(event.target.value)}>
            <option value="">All statuses</option>
            {['SUBMITTED','UNDER_REVIEW','ASSIGNED','IN_PROGRESS','ON_HOLD','RESOLVED','CLOSED','REJECTED'].map((item) => <option key={item} value={item}>{item.replaceAll('_',' ')}</option>)}
          </select>
        </div>
        <ComplaintTable complaints={filtered} />
      </section>
    </div>
  )
}
