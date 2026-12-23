const tones = {
  SUBMITTED: 'blue', 'UNDER_REVIEW': 'indigo', ASSIGNED: 'cyan', ACCEPTED: 'cyan',
  IN_PROGRESS: 'amber', 'ON_HOLD': 'orange', RESOLVED: 'green', CLOSED: 'green',
  REOPENED: 'indigo', REJECTED: 'red', CRITICAL: 'red', HIGH: 'orange',
  MEDIUM: 'amber', LOW: 'blue', ACTIVE: 'green', INACTIVE: 'red',
}

export default function StatusBadge({ status }) {
  return <span className={`badge badge-${tones[status] || 'slate'}`}>{status.replaceAll('_', ' ')}</span>
}
