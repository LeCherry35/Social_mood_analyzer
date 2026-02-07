import { useState, useEffect } from 'react'
import { getAnalytics } from './services/api'
import EmotionPolarizationMatrix from './components/EmotionPolarizationMatrix'
import './App.css'

function App() {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getAnalytics()
      setAnalytics(data)
    } catch (err) {
      setError(err.response?.data?.message || err.message || 'Failed to connect to API')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="App">
      <h1>Social Mood Analyzer</h1>

      <div className="card">
        <h2>Emotion–Polarization Matrix</h2>
        {loading && <p>Loading analytics...</p>}
        {error && (
          <div style={{ color: '#ff6b6b' }}>
            <p>Error: {error}</p>
            <button onClick={fetchData}>Retry</button>
          </div>
        )}
        {!loading && analytics && <EmotionPolarizationMatrix data={analytics} />}
        {!loading && !analytics && !error && <p style={{ color: '#aaa' }}>No analytics data.</p>}
      </div>
    </div>
  )
}

export default App
