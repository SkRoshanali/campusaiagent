import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { apiCall } from '../api/client'
import Navbar from '../components/Navbar'
import './Profile.css'
import { LogOut } from 'lucide-react'

export default function Profile() {
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: () => apiCall('/users/me/stats'),
  })

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="profile">
      <Navbar />

      <main className="profile-main">
        <div className="profile-card">
          <div className="profile-header">
            <div className="avatar">{user?.name?.[0] || 'U'}</div>
            <div className="profile-info">
              <h1>{user?.name}</h1>
              <p>{user?.email}</p>
              <p className="joined">Joined {new Date(user?.created_at).toLocaleDateString()}</p>
            </div>
            <button onClick={handleLogout} className="btn btn-outline">
              <LogOut size={20} /> Logout
            </button>
          </div>

          {stats && (
            <div className="profile-stats">
              <div className="stat-item">
                <span className="stat-label">Current Streak</span>
                <span className="stat-value">{stats.streak_count} days 🔥</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Problems Solved</span>
                <span className="stat-value">{stats.total_solved}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Active Courses</span>
                <span className="stat-value">{stats.course_progress?.length || 0}</span>
              </div>
            </div>
          )}

          {stats?.course_progress && stats.course_progress.length > 0 && (
            <div className="course-list">
              <h2>Course Progress</h2>
              {stats.course_progress.map((course) => (
                <div key={course.course_id} className="course-item">
                  <div className="course-info">
                    <h3>{course.course_name}</h3>
                    <p>
                      {course.solved_problems} / {course.total_problems} problems solved
                    </p>
                  </div>
                  <div className="course-progress">
                    <div className="progress-bar">
                      <div
                        className="progress-fill"
                        style={{ width: `${course.progress_percent}%` }}
                      />
                    </div>
                    <span className="progress-text">{course.progress_percent?.toFixed(0)}%</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
