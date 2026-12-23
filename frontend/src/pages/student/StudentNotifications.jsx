import { useEffect, useState } from 'react'
import { Bell, CheckCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuth } from '../../contexts/AuthContext'
import { notificationService } from '../../services/notificationService'
import { mockNotifications } from '../../mock/mockData'

export default function StudentNotifications() {
  const { isMock } = useAuth()
  const [items, setItems] = useState([])

  useEffect(() => {
    if (isMock) { setItems(mockNotifications); return }
    notificationService.list().then((response) => setItems(response.data.data?.notifications || [])).catch(() => setItems([]))
  }, [isMock])

  const markAll = async () => {
    if (!isMock) await notificationService.markAllRead().catch(() => null)
    setItems((current) => current.map((item) => ({ ...item, read: true })))
    toast.success('All notifications marked read')
  }

  const markRead = async (id) => {
    if (!isMock) await notificationService.markRead(id).catch(() => null)
    setItems((current) => current.map((item) => item.id === id ? { ...item, read: true } : item))
  }

  return (
    <div className="page narrow-page">
      <div className="page-heading"><div><span>Inbox</span><h1>Notifications</h1><p>Updates about your reports and resolutions.</p></div><button className="button button-secondary" onClick={markAll}><CheckCheck size={16}/> Mark all read</button></div>
      <section className="notification-list">
        {items.map((item) => <button key={item.id} className={`notification-row ${item.read ? '' : 'unread'}`} onClick={() => markRead(item.id)}><span className="notification-icon"><Bell /></span><span><strong>{item.title}</strong><p>{item.message}</p><small>{new Date(item.created_at).toLocaleString()}</small></span>{!item.read && <i />}</button>)}
        {!items.length && <div className="empty-state"><strong>No notifications</strong><p>Your updates will appear here.</p></div>}
      </section>
    </div>
  )
}
