import { ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'
import ProblemItem from './ProblemItem'
import './RoadmapTopic.css'

export default function RoadmapTopic({ topic, onProblemClick, onStatusChange }) {
  const [expanded, setExpanded] = useState(true)

  return (
    <div className="roadmap-topic">
      <button
        className="topic-header"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="topic-info">
          <div className={`toggle-icon ${expanded ? 'expanded' : ''}`}>
            {expanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
          </div>
          <div className="topic-details">
            <h3>{topic.name}</h3>
            <span className="progress-ring">{topic.completion_ratio}</span>
          </div>
        </div>
        <div className="progress-bar topic-progress">
          <div
            className="progress-fill"
            style={{ width: `${topic.progress_percent}%` }}
          />
        </div>
      </button>

      {expanded && (
        <div className="problems-list">
          {topic.problems?.map((problem) => (
            <ProblemItem
              key={problem.id}
              problem={problem}
              onClick={() => onProblemClick(problem)}
              onStatusChange={(status) => onStatusChange(problem.id, status)}
            />
          ))}
        </div>
      )}
    </div>
  )
}
