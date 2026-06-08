import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'

function DropZone({ onUploadSuccess }) {
  const [uploading, setUploading] = useState(false)
  const [error, setError]         = useState(null)
  const [success, setSuccess]     = useState(null)

  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0]
    
    if (!file) return
    if (!file.name.endsWith('.csv')) {
      setError('Please upload a CSV file only')
      return
    }

    setUploading(true)
    setError(null)
    setSuccess(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await axios.post(
        'http://localhost:3000/api/simulate',
        formData,
        { headers: { 'Content-Type': 'multipart/form-data' } }
      )

      setSuccess(`Batch submitted. ID: ${response.data.batch_id}`)
      onUploadSuccess(response.data)

    } catch (err) {
      setError('Upload failed. Make sure the API server is running.')
    } finally {
      setUploading(false)
    }
  }, [onUploadSuccess])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ 
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    multiple: false
  })

  return (
    <div>
      <div 
        {...getRootProps()} 
        style={{
          border: `2px dashed ${isDragActive ? '#38bdf8' : '#334155'}`,
          borderRadius: '8px',
          padding: '3rem',
          textAlign: 'center',
          cursor: 'pointer',
          background: isDragActive ? '#0f2940' : '#0f172a',
          transition: 'all 0.2s'
        }}
      >
        <input {...getInputProps()} />
        {uploading ? (
          <p style={{ color: '#38bdf8' }}>Uploading...</p>
        ) : isDragActive ? (
          <p style={{ color: '#38bdf8' }}>Drop the CSV file here</p>
        ) : (
          <div>
            <p style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📂</p>
            <p style={{ color: '#94a3b8' }}>
              Drag and drop your CSV file here, or click to select
            </p>
            <p style={{ color: '#475569', fontSize: '0.85rem', marginTop: '0.5rem' }}>
              Only .csv files accepted
            </p>
          </div>
        )}
      </div>

      {error && (
        <p style={{ color: '#f87171', marginTop: '0.75rem' }}>{error}</p>
      )}
      {success && (
        <p style={{ color: '#4ade80', marginTop: '0.75rem' }}>{success}</p>
      )}
    </div>
  )
}

export default DropZone