import { Link, Outlet } from 'react-router-dom'

export default function PublicLayout() {
  return (
    <div className="public-shell">
      <header className="public-nav">
        <Link className="public-brand" to="/">
          <span className="brand-mark">CP</span><strong>CampusPulse AI</strong>
        </Link>
        <nav><a href="/#features">Features</a><a href="/#roles">Roles</a><Link to="/login">Sign in</Link></nav>
        <Link className="button button-primary" to="/register">Get started</Link>
      </header>
      <Outlet />
      <footer className="public-footer">
        <div><strong>CampusPulse AI</strong><p>Campus issue intelligence and resolution.</p></div>
        <p>© 2026 CampusPulse AI</p>
      </footer>
    </div>
  )
}
