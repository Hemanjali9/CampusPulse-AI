export default function KpiCard({ icon: Icon, label, value, detail, tone = 'blue' }) {
  return (
    <div className="kpi-card">
      <div className={`kpi-icon kpi-${tone}`}>{Icon && <Icon size={20} />}</div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
        {detail && <span>{detail}</span>}
      </div>
    </div>
  )
}
