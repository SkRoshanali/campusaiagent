import { X, ExternalLink } from 'lucide-react'
import { useState } from 'react'
import './ProblemModal.css'

export default function ProblemModal({ problem, onClose, onStatusChange }) {
  const [selectedStatus, setSelectedStatus] = useState(problem.status || 'not_started')
  const [notes, setNotes] = useState(problem.notes || '')

  const handleSubmit = () => {
    onStatusChange(selectedStatus, notes)
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>
          <X size={24} />
        </button>

        <div className="modal-header">
          <h2>{problem.title}</h2>
          <span className={`difficulty difficulty-${problem.difficulty?.toLowerCase()}`}>
            {problem.difficulty}
          </span>
        </div>

        <div className="modal-body">
          <div className="problem-info">
            <div className="info-row">
              <span className="label">Estimated Time:</span>
              <span className="value">{problem.estimated_minutes} minutes</span>
            </div>
            <div className="info-row">
              <span className="label">Tags:</span>
              <div className="tags">
                {problem.tags?.map((tag) => (
                  <span key={tag} className="tag">{tag}</span>
                ))}
              </div>
            </div>
          </div>

          <div className="form-group">
            <label>Your Notes</label>
            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Add your notes, approach, or mistakes..."
              rows={4}
            />
          </div>

          <div className="form-group">
            <label>Status</label>
            <div className="status-options">
              <button
                className={`status-btn ${selectedStatus === 'not_started' ? 'active' : ''}`}
                onClick={() => setSelectedStatus('not_started')}
              >
                Not Started
              </button>
              <button
                className={`status-btn ${selectedStatus === 'in_progress' ? 'active' : ''}`}
                onClick={() => setSelectedStatus('in_progress')}
              >
                In Progress
              </button>
              <button
                className={`status-btn ${selectedStatus === 'completed' ? 'active' : ''}`}
                onClick={() => setSelectedStatus('completed')}
              >
                Completed
              </button>
            </div>
          </div>

          <div className="modal-actions">
            <a
              href={problem.external_url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-outline"
            >
              <ExternalLink size={18} /> Solve on LeetCode
            </a>
            <button onClick={handleSubmit} className="btn btn-primary">
              Save Progress
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
