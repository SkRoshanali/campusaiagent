import './StatsCard.css'

export default function StatsCard({ label, value, unit = '' }) {
  return (
    <div className="stats-card">
      <div className="stats-value">{value}</div>
      <div className="stats-label">
        {label} {unit && <span className="stats-unit">{unit}</span>}
      </div>
    </div>
  )
}
