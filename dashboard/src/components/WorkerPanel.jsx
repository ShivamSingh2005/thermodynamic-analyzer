import { useState, useEffect } from 'react'
import axios from 'axios'

function WorkerPanel() {
  const [workers, setWorkers]   = useState([])
  const [count, setCount]       = useState(0)
  const [loading, setLoading]   = useState(false)

  // Fetch worker status every 3 seconds
  useEffect(() => {
    fetchWorkers()
    const interval = setInterval(fetchWorkers, 3000)
    return () => clearInterval(interval)
  }, [])

  const fetchWorkers = async () => {
    try {
      const res = await axios.get('${import.meta.env.VITE_API_URL}/api/workers')
      setWorkers(res.data.workers)
      setCount(res.data.count)
    } catch (err) {
      console.error('Failed to fetch workers:', err)
    }
  }

  const addWorker = async () => {
    setLoading(true)
    try {
      await axios.post('http://localhost:3000/api/workers/add')
      await fetchWorkers()
    } catch (err) {
      console.error('Failed to add worker:', err)
    } finally {
      setLoading(false)
    }
  }

  const removeWorker = async () => {
    setLoading(true)
    try {
      await axios.post('http://localhost:3000/api/workers/remove')
      await fetchWorkers()
    } catch (err) {
      console.error('Failed to remove worker:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      background: '#0f172a',
      borderRadius: '8px',
      padding: '1.5rem',
      border: '1px solid #334155'
    }}>

      {/* Header row */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '1.5rem'
      }}>
        <div>
          <p style={{ color: '#94a3b8', fontSize: '0.85rem' }}>
            Active workers
          </p>
          <p style={{ 
            color: '#4ade80', 
            fontSize: '2rem', 
            fontWeight: '700',
            lineHeight: 1.2
          }}>
            {count}
          </p>
        </div>

        {/* Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <button
            onClick={removeWorker}
            disabled={loading || count === 0}
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '50%',
              border: '1px solid #334155',
              background: '#1e293b',
              color: '#f87171',
              fontSize: '1.2rem',
              cursor: count === 0 ? 'not-allowed' : 'pointer',
              opacity: count === 0 ? 0.4 : 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            −
          </button>

          <span style={{ 
            color: '#e2e8f0', 
            fontSize: '1.5rem',
            fontWeight: '700',
            minWidth: '2rem',
            textAlign: 'center'
          }}>
            {count}
          </span>

          <button
            onClick={addWorker}
            disabled={loading || count >= 8}
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '50%',
              border: '1px solid #334155',
              background: '#1e293b',
              color: '#4ade80',
              fontSize: '1.2rem',
              cursor: count >= 8 ? 'not-allowed' : 'pointer',
              opacity: count >= 8 ? 0.4 : 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            +
          </button>
        </div>
      </div>

      {/* Worker list */}
      {workers.length === 0 ? (
        <p style={{ 
          color: '#475569', 
          fontSize: '0.85rem',
          textAlign: 'center',
          padding: '1rem'
        }}>
          No workers running. Click + to start one.
        </p>
      ) : (
        <div style={{ 
          display: 'flex', 
          flexDirection: 'column', 
          gap: '0.5rem' 
        }}>
          {workers.map((w, i) => (
            <div key={w.pid} style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.75rem',
              padding: '0.6rem 1rem',
              background: '#1e293b',
              borderRadius: '6px',
              border: '1px solid #334155'
            }}>
              <span style={{ 
                width: '8px', 
                height: '8px', 
                borderRadius: '50%', 
                background: '#4ade80',
                display: 'inline-block',
                boxShadow: '0 0 6px #4ade80'
              }} />
              <span style={{ color: '#e2e8f0', fontSize: '0.85rem' }}>
                Worker {i + 1}
              </span>
              <span style={{ 
                color: '#475569', 
                fontSize: '0.8rem',
                marginLeft: 'auto'
              }}>
                PID {w.pid}
              </span>
              <span style={{
                fontSize: '0.75rem',
                padding: '2px 8px',
                borderRadius: '999px',
                background: '#0f2940',
                color: '#38bdf8',
                border: '1px solid #1e4060'
              }}>
                running
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Max workers note */}
      <p style={{ 
        color: '#334155', 
        fontSize: '0.75rem',
        marginTop: '1rem',
        textAlign: 'center'
      }}>
        Maximum 8 workers
      </p>
    </div>
  )
}

export default WorkerPanel