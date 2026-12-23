import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  Bell, ChevronLeft, ChevronRight, LayoutDashboard, LogOut, Moon,
  Search, Sun, User, Menu, X,
} from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import { useTheme } from '../contexts/ThemeContext'

const roleNav = {
  STUDENT: [
    ['dashboard', 'Dashboard', LayoutDashboard],
    ['submit-complaint', 'Submit complaint', User],
    ['my-complaints', 'My complaints', Search],
    ['notifications', 'Notifications', Bell],
    ['profile', 'Profile', User],
  ],
  STAFF: [
    ['dashboard', 'Dashboard', LayoutDashboard],
    ['assigned-complaints', 'Assigned complaints', Search],
    ['history', 'History', ChevronRight],
    ['profile', 'Profile', User],
  ],
  ADMIN: [
    ['dashboard', 'Dashboard', LayoutDashboard],
    ['complaints', 'Complaints', Search],
    ['users', 'Users', User],
    ['staff', 'Staff', User],
    ['departments', 'Departments', LayoutDashboard],
    ['analytics', 'Analytics', LayoutDashboard],
    ['heatmap', 'Heatmap', LayoutDashboard],
    ['escalations', 'Escalations', Bell],
    ['settings', 'Settings', User],
  ],
}

export default function DashboardLayout() {
  const { user, logout, isMock } = useAuth()
  const { theme, toggleTheme } = useTheme()
  const navigate = useNavigate()
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const role = user?.role || 'STUDENT'
  const prefix = role.toLowerCase()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const items = roleNav[role] || roleNav.STUDENT

  return (
    <div className={`app-shell ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
        <div className="brand-row">
          <div className="brand-mark">CP</div>
          {!collapsed && <div><strong>CampusPulse</strong><span>AI Helpdesk</span></div>}
          <button className="mobile-close" onClick={() => setMobileOpen(false)} aria-label="Close navigation"><X /></button>
        </div>
        <nav>
          {items.map(([route, label, Icon]) => (
            <NavLink key={route} to={`/${prefix}/${route}`} onClick={() => setMobileOpen(false)}>
              <Icon size={18} /><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <button className="collapse-button" onClick={() => setCollapsed(!collapsed)} aria-label="Collapse sidebar">
          {collapsed ? <ChevronRight /> : <><ChevronLeft /><span>Collapse</span></>}
        </button>
      </aside>
      {mobileOpen && <button className="sidebar-backdrop" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />}
      <div className="workspace">
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setMobileOpen(true)} aria-label="Open navigation"><Menu /></button>
          <div className="search-box"><Search size={17} /><input aria-label="Search" placeholder="Search complaints, users, departments..." /></div>
          <div className="topbar-actions">
            {isMock && <span className="mock-indicator">Mock mode</span>}
            <button className="icon-button" onClick={toggleTheme} aria-label="Toggle theme">{theme === 'light' ? <Moon /> : <Sun />}</button>
            <button className="icon-button notification-button" aria-label="Notifications" onClick={() => navigate(`/${prefix}/notifications`)}><Bell /></button>
            <button className="profile-menu" onClick={() => navigate(`/${prefix}/profile`)}>
              <span className="avatar">{user.full_name?.[0] || 'U'}</span>
              <span className="profile-copy"><strong>{user.full_name}</strong><small>{role}</small></span>
            </button>
            <button className="icon-button" onClick={handleLogout} aria-label="Log out"><LogOut /></button>
          </div>
        </header>
        <main><Outlet /></main>
      </div>
    </div>
  )
}
