import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { apiCall } from '../api/client'
import Navbar from '../components/Navbar'
import RoadmapTopic from '../components/RoadmapTopic'
import ProblemModal from '../components/ProblemModal'
import { useState } from 'react'
import { ChevronRight } from 'lucide-react'
import './Roadmap.css'

export default function Roadmap() {
  const { courseId } = useParams()
  const navigate = useNavigate()
  const [selectedProblem, setSelectedProblem] = useState(null)

  const { data: roadmap, isLoading } = useQuery({
    queryKey: ['roadmap', courseId],
    queryFn: () => apiCall(`/courses/${courseId}/roadmap`),
  })

  const { data: recommendation } = useQuery({
    queryKey: ['recommendation', courseId],
    queryFn: () => apiCall(`/recommendations/next?course_id=${courseId}`).catch(() => null),
  })

  const updateProblemMutation = useMutation({
    mutationFn: (data) =>
      apiCall(`/problems/${data.problemId}/status`, {
        method: 'PATCH',
        body: JSON.stringify({ status: data.status, notes: data.notes }),
      }),
  })

  if (isLoading) return <div>Loading roadmap...</div>

  return (
    <div className="roadmap">
      <Navbar />

      <main className="roadmap-main">
        <div className="roadmap-header">
          <button onClick={() => navigate('/')} className="back-btn">
            <ChevronRight style={{ transform: 'rotate(180deg)' }} /> Back
          </button>
          <div>
            <h1>{roadmap?.course_name}</h1>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${roadmap?.total_progress_percent || 0}%` }}
              />
            </div>
            <p>{roadmap?.total_progress_percent?.toFixed(0) || 0}% Complete</p>
          </div>
        </div>

        {recommendation && (
          <div className="recommendation-banner">
            <h3>📚 Next Recommended</h3>
            <p>{recommendation.problem.title} ({recommendation.problem.difficulty})</p>
            <button onClick={() => setSelectedProblem(recommendation.problem)} className="btn btn-sm">
              View Problem
            </button>
          </div>
        )}

        <div className="topics-container">
          {roadmap?.topics?.map((topic) => (
            <RoadmapTopic
              key={topic.id}
              topic={topic}
              onProblemClick={(problem) => setSelectedProblem(problem)}
              onStatusChange={(problemId, status) => {
                updateProblemMutation.mutate({ problemId, status })
              }}
            />
          ))}
        </div>
      </main>

      {selectedProblem && (
        <ProblemModal
          problem={selectedProblem}
          onClose={() => setSelectedProblem(null)}
          onStatusChange={(status, notes) => {
            updateProblemMutation.mutate({ problemId: selectedProblem.id, status, notes })
            setSelectedProblem(null)
          }}
        />
      )}
    </div>
  )
}
