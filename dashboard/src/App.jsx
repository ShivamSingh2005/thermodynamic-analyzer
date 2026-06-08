import { useState } from 'react'
import DropZone from './components/DropZone'
import JobCard from './components/JobCard'
import Charts from './components/Charts'
import WorkerPanel from './components/WorkerPanel'
import './App.css'

function App() {
  const [batchId, setBatchId]   = useState(null)
  const [results, setResults]   = useState([])
  const [total, setTotal]       = useState(0)

  return (
    <div className="app">
      <header className="header">
        <h1>Thermodynamic State Analyzer</h1>
        <p>High-throughput async psychrometric solver</p>
      </header>

      

      <main className="main">

      {/* Worker Management */}
      <section className="section">
        <h2>Worker Management</h2>
        <WorkerPanel />
      </section>

        {/* Upload Zone */}
        <section className="section">
          <h2>Upload Sensor Data</h2>
          <DropZone 
            onUploadSuccess={(data) => {
              setBatchId(data.batch_id)
              setTotal(data.total)
            }} 
          />
        </section>

        {/* Job Progress */}
        {batchId && (
          <section className="section">
            <h2>Job Progress</h2>
            <JobCard 
              batchId={batchId} 
              total={total}
              onResults={(data) => setResults(data)}
            />
          </section>
        )}

        {/* Charts */}
        {results.length > 0 && (
          <section className="section">
            <h2>Results</h2>
            <Charts results={results} />
          </section>
        )}
      </main>
    </div>
  )
}

export default App