import { useState, useEffect } from 'react'
import { getHealth } from './services/api'
import './App.css'

function App() {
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
    <div className="App">
      <h1>Social Mood Analyzer</h1>

      <div className="card">
        <h2>Backend Health Status</h2>

        {loading && <p>Loading...</p>}

        {error && (
          <div style={{ color: 'red' }}>
            <p>Error: {error}</p>
            <button onClick={fetchHealth}>Retry</button>
          </div>
        )}

        {health && !loading && (
          <div style={{ textAlign: 'left' }}>
            <p><strong>Status:</strong> <span style={{ color: health.status === 'ok' ? 'green' : 'red' }}>{health.status}</span></p>
            <p><strong>Environment:</strong> {health.environment}</p>
            <p><strong>MongoDB:</strong> <span style={{ color: health.mongodb === 'connected' ? 'green' : 'red' }}>{health.mongodb}</span></p>
            <p><strong>Uptime:</strong> {Math.round(health.uptime)}s</p>
            <p><strong>Timestamp:</strong> {new Date(health.timestamp).toLocaleString()}</p>
            <button onClick={fetchHealth}>Refresh</button>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
