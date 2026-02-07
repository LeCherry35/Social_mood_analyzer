import { useState, useEffect } from 'react'
import { getHealth } from '../services/api'

function Home() {
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchHealth()
  }, [])

  const fetchHealth = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getHealth()
      setHealth(data)
    } catch (err) {
      setError(err.response?.data?.message || err.message || 'Failed to connect to API')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div styles={{ padding: '20px', maxWidth: '800px', margin: '0 auto' }}>
      <h2>Welcome to Social Mood Analyzer</h2>
      <p>This platform analyzes social media comments and articles to provide insights into public sentiment, emotions, and trends.</p>

      <div className="card">
        <h2>Backend Health Status</h2>

        {loading && <p>Loading...</p>}

        {error && (
          <div>
            <p styles={{ color: 'red' }}>Error: {error}</p>
            <button onClick={fetchHealth}>Retry</button>
          </div>
        )}

        {health && !loading && (
          <div styles={{ textAlign: 'left' }}>
            <p><strong>Status:</strong> <span styles={{ color: health.status === 'ok' ? 'green' : 'red' }}>{health.status}</span></p>
            <p><strong>Environment:</strong> {health.environment}</p>
            <p><strong>MongoDB:</strong> <span styles={{ color: health.mongodb === 'connected' ? 'green' : 'red' }}>{health.mongodb}</span></p>
            <p><strong>Uptime:</strong> {Math.round(health.uptime)}s</p>
            <p><strong>Timestamp:</strong> {new Date(health.timestamp).toLocaleString()}</p>
            <button onClick={fetchHealth}>Refresh</button>
          </div>
        )}
      </div>
    </div>
  )
}

export default Home
