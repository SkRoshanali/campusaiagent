import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { apiCall } from '../api/client'
import { useAuthStore } from '../store/authStore'
import Navbar from '../components/Navbar'
import CourseCard from '../components/CourseCard'
import StatsCard from '../components/StatsCard'
import NudgesPanel from '../components/NudgesPanel'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import './Dashboard.css'

export default function Dashboard() {
  const navigate = useNavigate()
  const { user } = useAuthStore()

  const { data: courses = [], isLoading: coursesLoading } = useQuery({
    queryKey: ['courses'],
    queryFn: () => apiCall('/courses'),
  })

  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: () => apiCall('/users/me/stats'),
    refetchInterval: 30000,
  })

  const handleEnrollCourse = async (courseId) => {
    try {
      await apiCall(`/courses/${courseId}/enroll`, { method: 'POST' })
      navigate(`/roadmap/${courseId}`)
    } catch (err) {
      console.error('Enrollment failed:', err)
    }
  }

  return (
    <div className="dashboard">
      <Navbar />
      
      <main className="dashboard-main">
        <div className="dashboard-header">
          <div className="greeting">
            <h1>Welcome, {user?.name || 'Learner'}!</h1>
            <p>Your personalized learning dashboard</p>
          </div>
          <NudgesPanel />
        </div>

        {/* Stats Row */}
        {stats && (
          <div className="stats-row">
            <StatsCard label="Streak" value={stats.streak_count} unit="days" />
            <StatsCard label="Problems Solved" value={stats.total_solved} />
            <StatsCard label="Courses Active" value={stats.course_progress?.length || 0} />
          </div>
        )}

        {/* Difficulty Breakdown Chart */}
        {stats?.difficulty_breakdown && (
          <div className="chart-container">
            <h2>Difficulty Breakdown</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={[
                { name: 'Easy', solved: stats.difficulty_breakdown.easy_solved, total: stats.difficulty_breakdown.easy_total },
                { name: 'Medium', solved: stats.difficulty_breakdown.medium_solved, total: stats.difficulty_breakdown.medium_total },
                { name: 'Hard', solved: stats.difficulty_breakdown.hard_solved, total: stats.difficulty_breakdown.hard_total },
              ]}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="solved" fill="#8b5cf6" name="Solved" />
                <Bar dataKey="total" fill="#e5e7eb" name="Total" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Courses Section */}
        <section className="courses-section">
          <h2>Learning Tracks</h2>
          {coursesLoading ? (
            <div className="loading">Loading courses...</div>
          ) : (
            <div className="courses-grid">
              {courses.map((course) => (
                <CourseCard
                  key={course.id}
                  course={course}
                  progress={stats?.course_progress?.find(c => c.course_id === course.id)}
                  onEnroll={() => handleEnrollCourse(course.id)}
                />
              ))}
            </div>
          )}
        </section>

        {/* Activity Heatmap */}
        {stats?.activity_heatmap?.length > 0 && (
          <div className="heatmap-container">
            <h2>Recent Activity</h2>
            <div className="activity-heatmap">
              {stats.activity_heatmap.map((day, idx) => (
                <div
                  key={idx}
                  className="heatmap-cell"
                  style={{ opacity: Math.min(day.count / 5, 1) }}
                  title={`${day.date}: ${day.count} problems`}
                />
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
