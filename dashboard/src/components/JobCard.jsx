import { useState, useEffect } from 'react'
import axios from 'axios'



function JobCard({ batchId, total, onResults }) {
  const [processed, setProcessed] = useState(0)
  const [status, setStatus]       = useState('processing')
  const [percent, setPercent]     = useState('0%')
  const [elapsed, setElapsed]   = useState(0)
  const [rate, setRate]         = useState(0)

  useEffect(() => {
    if (!batchId) return

    // Poll status every 2 seconds
    const interval = setInterval(async () => {
      try {
        const res = await axios.get(
          `${import.meta.env.VITE_API_URL}/api/status/${batchId}`
        )
        
        setProcessed(res.data.processed)
        setPercent(res.data.percent)
        setStatus(res.data.status)
        setElapsed(res.data.elapsed_sec)
        setRate(res.data.rate_per_sec)

        // If completed fetch results
        if (res.data.status === 'completed') {
          clearInterval(interval)
          
          const resultsRes = await axios.get(
            `${import.meta.env.VITE_API_URL}/api/results/${batchId}`
          )
          onResults(resultsRes.data.results)
        }

      } catch (err) {
        console.error('Status check failed:', err)
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [batchId])

  const progressWidth = total > 0 ? (processed / total) * 100 : 0

  return (
    <div style={{
      background: '#0f172a',
      borderRadius: '8px',
      padding: '1.5rem',
      border: '1px solid #334155'
    }}>
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between',
        marginBottom: '0.75rem'
      }}>
        <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>
          Batch ID: {batchId.slice(0, 8)}...
        </span>
        <span style={{ 
          color: status === 'completed' ? '#4ade80' : '#38bdf8',
          fontSize: '0.85rem',
          fontWeight: '600'
        }}>
          {status === 'completed' ? '✓ Completed' : '⟳ Processing...'}
        </span>
      </div>

      {/* Progress Bar */}
      <div style={{
        background: '#1e293b',
        borderRadius: '999px',
        height: '8px',
        overflow: 'hidden',
        marginBottom: '0.75rem'
      }}>
        <div style={{
          width: `${progressWidth}%`,
          height: '100%',
          background: status === 'completed' ? '#4ade80' : '#38bdf8',
          borderRadius: '999px',
          transition: 'width 0.5s ease'
        }} />
      </div>

      {/* Stats Row */}
<div style={{
    display: 'flex',
    gap: '1rem',
    marginTop: '1rem'
}}>

    {/* Time */}
    <div style={{
        flex: 1,
        background: '#1e293b',
        borderRadius: '8px',
        padding: '0.75rem 1rem',
        border: '1px solid #334155'
    }}>
        <p style={{ 
            color: '#475569', 
            fontSize: '0.75rem',
            marginBottom: '0.25rem'
        }}>
            {status === 'completed' ? 'Total time' : 'Elapsed time'}
        </p>
        <p style={{ 
            color: '#fb923c', 
            fontSize: '1.4rem',
            fontWeight: '700'
        }}>
            {elapsed || 0}s
        </p>
    </div>

    {/* Rate */}
    <div style={{
        flex: 1,
        background: '#1e293b',
        borderRadius: '8px',
        padding: '0.75rem 1rem',
        border: '1px solid #334155'
    }}>
        <p style={{ 
            color: '#475569', 
            fontSize: '0.75rem',
            marginBottom: '0.25rem'
        }}>
            Processing rate
        </p>
        <p style={{ 
            color: '#38bdf8', 
            fontSize: '1.4rem',
            fontWeight: '700'
        }}>
            {(rate || 0).toLocaleString()} rec/s
        </p>
    </div>

    {/* Records */}
    <div style={{
        flex: 1,
        background: '#1e293b',
        borderRadius: '8px',
        padding: '0.75rem 1rem',
        border: '1px solid #334155'
    }}>
        <p style={{ 
            color: '#475569', 
            fontSize: '0.75rem',
            marginBottom: '0.25rem'
        }}>
            Processed
        </p>
        <p style={{ 
            color: '#0b0b0b', 
            fontSize: '1.4rem',
            fontWeight: '700'
        }}>
            {(processed || 0).toLocaleString()}
        </p>
    </div>

</div>

      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between',
        color: '#475569',
        fontSize: '0.85rem'
      }}>
        <span>Processed: {processed} of {total} records</span>
        <span>{percent}</span>
      </div>
    </div>
  )
}

export default JobCard