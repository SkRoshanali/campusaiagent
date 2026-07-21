import { useQuery } from '@tanstack/react-query'
import { apiCall } from '../api/client'
import { X, Award } from 'lucide-react'
import { useState } from 'react'
import './NudgesPanel.css'

export default function NudgesPanel() {
  const [dismissedNudges, setDismissedNudges] = useState(new Set())

  const { data: nudges = [] } = useQuery({
    queryKey: ['nudges'],
    queryFn: () => apiCall('/nudges/pending'),
    refetchInterval: 10000,
  })

  const handleRespond = async (nudgeId, response) => {
    try {
      await apiCall(`/nudges/${nudgeId}/respond`, {
        method: 'POST',
        body: JSON.stringify({ response }),
      })
      setDismissedNudges((prev) => new Set([...prev, nudgeId]))
    } catch (err) {
      console.error('Failed to respond to nudge:', err)
    }
  }

  const visibleNudges = nudges.filter((n) => !dismissedNudges.has(n.id))

  if (visibleNudges.length === 0) return null

  return (
    <div className="nudges-panel">
      {visibleNudges.map((nudge) => (
        <div key={nudge.id} className={`nudge nudge-${nudge.type}`}>
          <div className="nudge-header">
            <Award size={20} />
            <h3>
              {nudge.type === 'completed_n_problems' &&
                `Great Work! ${nudge.trigger_context.count} problems completed!`}
              {nudge.type === 'topic_completed' &&
                `Topic Complete: ${nudge.trigger_context.topic_name} 🎉`}
              {nudge.type === 'inactivity' &&
                'Welcome back! Time to get coding 👋'}
            </h3>
            <button
              className="nudge-close"
              onClick={() => handleRespond(nudge.id, 'dismiss')}
            >
              <X size={18} />
            </button>
          </div>

          <div className="nudge-actions">
            {nudge.type === 'completed_n_problems' && (
              <>
                <button
                  className="btn btn-sm btn-primary"
                  onClick={() => handleRespond(nudge.id, 'continue')}
                >
                  Keep Going
                </button>
                <button
                  className="btn btn-sm btn-outline"
                  onClick={() => handleRespond(nudge.id, 'switch')}
                >
                  Switch Course
                </button>
              </>
            )}
            {nudge.type === 'topic_completed' && (
              <button
                className="btn btn-sm btn-primary"
                onClick={() => handleRespond(nudge.id, 'continue')}
              >
                Next Topic
              </button>
            )}
            {nudge.type === 'inactivity' && (
              <button
                className="btn btn-sm btn-primary"
                onClick={() => handleRespond(nudge.id, 'continue')}
              >
                Start Learning
              </button>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}
