import { Link } from 'react-router-dom'
import StatusBadge from './StatusBadge'

export default function ComplaintTable({ complaints, basePath = '/student/complaints', compact = false }) {
  if (!complaints.length) {
    return <div className="empty-state"><strong>No complaints found</strong><p>Try changing your filters.</p></div>
  }
  return (
    <div className="table-wrap">
      <table>
        <thead><tr>
          <th>Complaint</th><th>Category</th><th>Priority</th>
          <th>Status</th>{!compact && <th>Department</th>}
          <th>Updated</th>
        </tr></thead>
        <tbody>
          {complaints.map((item) => (
            <tr key={item.id}>
              <td><Link className="table-title" to={`${basePath}/${item.id}`}><b>{item.id}</b><span>{item.title}</span></Link></td>
              <td>{item.category.replaceAll('_', ' ')}</td>
              <td><StatusBadge status={item.priority} /></td>
              <td><StatusBadge status={item.status} /></td>
              {!compact && <td>{item.assigned_department || 'Unassigned'}</td>}
              <td>{new Date(item.updated_at).toLocaleDateString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
