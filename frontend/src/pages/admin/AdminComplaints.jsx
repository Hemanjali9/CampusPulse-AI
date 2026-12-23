import { useEffect, useMemo, useState } from 'react'
import ComplaintTable from '../../components/ComplaintTable'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'
import { mockComplaints } from '../../mock/mockData'

export default function AdminComplaints() {
  const { isMock } = useAuth()
  const [items, setItems] = useState([])
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')

  useEffect(() => {
    if (isMock) { setItems(mockComplaints); return }
    adminService.complaints().then((response) => setItems(response.data.data?.complaints || [])).catch(() => setItems([]))
  }, [isMock])

  const filtered = useMemo(() => items.filter((item) =>
    (!category || item.category === category) &&
    (!search || `${item.title} ${item.id}`.toLowerCase().includes(search.toLowerCase()))
  ), [items, search, category])

  return <div className="page"><div className="page-heading"><div><span>Issue operations</span><h1>All complaints</h1><p>Review, assign and monitor campus reports.</p></div></div><section className="panel"><div className="filter-bar"><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search complaints..." /><select value={category} onChange={(event) => setCategory(event.target.value)}><option value="">All categories</option>{['CLASSROOM','WIFI_NETWORK','HOSTEL','WATER_SUPPLY','ELECTRICITY'].map((item) => <option key={item} value={item}>{item.replaceAll('_',' ')}</option>)}</select></div><ComplaintTable complaints={filtered} basePath="/admin/complaints" /></section></div>
}
