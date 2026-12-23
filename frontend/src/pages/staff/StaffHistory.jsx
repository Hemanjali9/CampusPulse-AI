import ComplaintTable from '../../components/ComplaintTable'
import { mockComplaints } from '../../mock/mockData'

export default function StaffHistory() {
  return <div className="page"><div className="page-heading"><div><span>Completed work</span><h1>Resolution history</h1><p>Previously handled complaints and outcomes.</p></div></div><section className="panel"><ComplaintTable complaints={mockComplaints.filter((item) => item.status === 'RESOLVED')} basePath="/staff/complaints" /></section></div>
}
