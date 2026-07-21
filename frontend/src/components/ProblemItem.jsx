import { CheckCircle, Circle, Clock } from 'lucide-react'
import './ProblemItem.css'

export default function ProblemItem({ problem, onClick, onStatusChange }) {
  const getDifficultyClass = (difficulty) => {
    return `difficulty-${difficulty?.toLowerCase() || 'easy'}`
  }

  const getStatusIcon = (status) => {
    if (status === 'completed') return <CheckCircle className="status-icon completed" size={20} />
    if (status === 'in_progress') return <Clock className="status-icon in-progress" size={20} />
    return <Circle className="status-icon" size={20} />
  }

  return (
    <div className="problem-item">
      <div className="problem-left">
        <button className="status-btn" onClick={() => onStatusChange('completed')}>
          {getStatusIcon(problem.status)}
        </button>
        <div className="problem-details">
          <h4>{problem.title}</h4>
          <div className="problem-meta">
            <span className={`difficulty ${getDifficultyClass(problem.difficulty)}`}>
              {problem.difficulty}
            </span>
            <span className="time-estimate">
              ~{problem.estimated_minutes} min
            </span>
          </div>
        </div>
      </div>

      <button onClick={onClick} className="btn btn-sm btn-outline">
        Solve
      </button>
    </div>
  )
}
