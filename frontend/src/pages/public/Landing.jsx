import { Link } from 'react-router-dom'
import { ArrowRight, BarChart3, Bot, CheckCircle2, Clock3, ShieldCheck } from 'lucide-react'

export default function Landing() {
  return (
    <main>
      <section className="landing-hero">
        <div className="hero-copy">
          <span className="eyebrow">AI-powered campus operations</span>
          <h1>Resolve campus issues before they escalate.</h1>
          <p>CampusPulse connects students, departments and administrators in one intelligent issue-resolution platform.</p>
          <div className="hero-actions">
            <Link className="button button-primary" to="/register">Report an issue <ArrowRight size={17} /></Link>
            <Link className="button button-secondary" to="/login">Sign in</Link>
          </div>
        </div>
        <div className="product-preview">
          <div className="preview-top"><span /><span /><span /></div>
          <div className="preview-layout">
            <aside><b>CP</b><i /><i /><i /><i /></aside>
            <div className="preview-content">
              <div className="preview-heading"><div><small>Campus overview</small><b>Issue intelligence</b></div><span>Live</span></div>
              <div className="preview-kpis"><div><small>Total issues</small><strong>248</strong></div><div><small>Resolved</small><strong>172</strong></div><div><small>Critical</small><strong>8</strong></div></div>
              <div className="preview-chart"><span /><span /><span /><span /><span /><span /><span /></div>
            </div>
          </div>
        </div>
      </section>

      <section className="landing-section" id="how">
        <div className="section-heading"><span>How it works</span><h2>From report to resolution</h2></div>
        <div className="step-grid">
          {[
            ['01', 'Report an issue', 'Students submit a clear description, location and supporting evidence.'],
            ['02', 'AI analyzes it', 'CampusPulse identifies category, urgency, duplicates and responsible departments.'],
            ['03', 'Teams respond', 'Authorized staff accept assignments and manage visible status transitions.'],
            ['04', 'Resolution closes the loop', 'Staff document work, students confirm resolution and data improves.'],
          ].map(([number, title, text]) => <article key={number}><span>{number}</span><h3>{title}</h3><p>{text}</p></article>)}
        </div>
      </section>

      <section className="landing-section feature-section" id="features">
        <div className="section-heading"><span>Platform features</span><h2>Built for faster campus operations</h2></div>
        <div className="feature-grid">
          {[
            [Bot, 'Intelligent classification', 'AI summarizes issues and recommends categories and departments.'],
            [ShieldCheck, 'Priority safeguards', 'Rule-based emergency detection cannot be overridden by text generation.'],
            [Clock3, 'Live tracking', 'Role-aware timelines keep every stakeholder informed.'],
            [BarChart3, 'Campus analytics', 'Real complaint data powers workload, trend and SLA views.'],
            [CheckCircle2, 'Duplicate awareness', 'Potentially related complaints are surfaced for administrator review.'],
          ].map(([Icon, title, text]) => <article key={title}><Icon /><h3>{title}</h3><p>{text}</p></article>)}
        </div>
      </section>

      <section className="landing-section role-section" id="roles">
        <div className="section-heading"><span>Role-specific workspaces</span><h2>One platform, three clear responsibilities</h2></div>
        <div className="role-grid">
          {[
            ['Student', 'Submit issues, follow progress, confirm resolutions and provide feedback.'],
            ['Department staff', 'Review assignments, update status, document work and upload proof.'],
            ['Administrator', 'Monitor campus health, manage users and departments, and control escalations.'],
          ].map(([title, text]) => <article key={title}><h3>{title}</h3><p>{text}</p><span>Explore workspace <ArrowRight size={15} /></span></article>)}
        </div>
      </section>
    </main>
  )
}
