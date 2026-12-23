import { useState } from 'react'
import { Link } from 'react-router-dom'

export default function ForgotPassword() {
  const [sent, setSent] = useState(false)
  return (
    <main className="auth-page">
      <section className="auth-card">
        <h1>Reset your password</h1>
        {sent ? (
          <div className="success-panel"><strong>Request submitted</strong><p>Contact your campus administrator if reset instructions do not arrive.</p></div>
        ) : (
          <form onSubmit={(event) => { event.preventDefault(); setSent(true) }}>
            <label>College email<input type="email" required placeholder="you@college.edu" /></label>
            <button className="button button-primary button-full">Request reset</button>
          </form>
        )}
        <p className="auth-switch"><Link to="/login">Back to sign in</Link></p>
      </section>
    </main>
  )
}
