import { Play } from 'lucide-react'
import './CourseCard.css'

export default function CourseCard({ course, progress, onEnroll }) {
  return (
    <div className="course-card">
      {course.icon_url && (
        <div className="course-icon">
          <img src={course.icon_url} alt={course.name} />
        </div>
      )}

      <div className="course-content">
        <h3>{course.name}</h3>
        <p className="course-description">{course.description}</p>

        {progress ? (
          <div className="progress-section">
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${progress.progress_percent}%` }}
              />
            </div>
            <span className="progress-text">
              {progress.solved_problems}/{progress.total_problems} solved
            </span>
          </div>
        ) : null}
      </div>

      <button onClick={onEnroll} className="btn btn-primary">
        <Play size={18} /> {progress ? 'Continue' : 'Start'}
      </button>
    </div>
  )
}
