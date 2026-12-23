import { useEffect, useState } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import { staffService } from '../../services/staffService'
import { mockComplaints } from '../../mock/mockData'
import ComplaintTable from '../../components/ComplaintTable'

export default function AssignedComplaints() {
  const { isMock } = useAuth()
  const [complaints, setComplaints] = useState([])
  const [priority, setPriority] = useState('')

  useEffect(() => {
    if (isMock) { setComplaints(mockComplaints); return }
    staffService.assigned().then((response) => setComplaints(response.data.data?.complaints || [])).catch(() => setComplaints([]))
  }, [isMock])

  const filtered = complaints.filter((item) => !priority || item.priority === priority)
  return (
    <div className="page"><div className="page-heading"><div><span>Work queue</span><h1>Assigned complaints</h1><p>Manage complaints assigned to your department and user.</p></div></div>
      <section className="panel"><div className="filter-bar"><input placeholder="Search assignments..." /><select value={priority} onChange={(event) => setPriority(event.target.value)}><option value="">All priorities</option>{['LOW','MEDIUM','HIGH','CRITICAL'].map((item) => <option key={item}>{item}</option>)}</select></div><ComplaintTable complaints={filtered} basePath="/staff/complaints" /></section>
    </div>
  )
}
