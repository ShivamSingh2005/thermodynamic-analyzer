import {
  LineChart, Line, XAxis, YAxis,
  CartesianGrid, Tooltip, Legend,
  ScatterChart, Scatter, ResponsiveContainer
} from 'recharts'

function Charts({ results }) {
    const totalResults = results.length
    const displayResults = results.slice(0, 100)
  // Prepare data for charts
  const chartData = results.slice(0, 100).map((r, i) => ({
    name:    r.sensor_id || `S${i + 1}`,
    h:       parseFloat(r.h),
    s:       parseFloat(r.s),
    T_dew:   parseFloat(r.T_dew),
    T_wb:    parseFloat(r.T_wb),
    omega:   parseFloat(r.omega),
    T:       parseFloat(r.T),
  }))

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>

      {/* Summary Banner */}
      <h3 style={{ 
        color: '#94a3b8', 
        marginBottom: '0.5rem',
        fontSize: '0.95rem'
        }}>
        Full Results Table
        </h3>
        <p style={{ 
        color: '#475569', 
        fontSize: '0.8rem',
        marginBottom: '1rem'
        }}>
        Showing first 100 of {totalResults.toLocaleString()} processed records
        </p>
      <div style={{
        background: '#0f172a',
        border: '1px solid #334155',
        borderRadius: '8px',
        padding: '1rem 1.5rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <div>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>
            Total records processed
          </span>
          <p style={{ 
            color: '#4ade80', 
            fontSize: '1.8rem', 
            fontWeight: '700',
            lineHeight: 1.2
          }}>
            {totalResults.toLocaleString()}
          </p>
        </div>
        <div style={{ textAlign: 'right' }}>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>
            Displaying in charts
          </span>
          <p style={{ 
            color: '#38bdf8', 
            fontSize: '1.8rem', 
            fontWeight: '700',
            lineHeight: 1.2
          }}>
            {Math.min(100, totalResults).toLocaleString()}
          </p>
        </div>
        <div style={{ textAlign: 'center' }}>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>
            Sensors active
          </span>
          <p style={{ 
            color: '#fb923c', 
            fontSize: '1.8rem', 
            fontWeight: '700',
            lineHeight: 1.2
          }}>
            {new Set(displayResults.map(r => r.sensor_id)).size}
          </p>
        </div>
      </div>

      {/* Chart 1: Enthalpy */}
      <div>
        <h3 style={{ 
          color: '#94a3b8', 
          marginBottom: '1rem',
          fontSize: '0.95rem'
        }}>
          Specific Enthalpy (h) per Sensor — kJ/kg
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="name" stroke="#475569" />
            <YAxis stroke="#475569" />
            <Tooltip 
              contentStyle={{ 
                background: '#1e293b', 
                border: '1px solid #334155',
                borderRadius: '8px'
              }} 
            />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="h" 
              stroke="#38bdf8" 
              strokeWidth={2}
              dot={{ fill: '#38bdf8' }}
              name="Enthalpy h (kJ/kg)"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Chart 2: Dew Point and Wet Bulb */}
      <div>
        <h3 style={{ 
          color: '#94a3b8', 
          marginBottom: '1rem',
          fontSize: '0.95rem'
        }}>
          Critical Temperatures per Sensor — °C
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="name" stroke="#475569" />
            <YAxis stroke="#475569" />
            <Tooltip 
              contentStyle={{ 
                background: '#1e293b', 
                border: '1px solid #334155',
                borderRadius: '8px'
              }} 
            />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="T_dew" 
              stroke="#f472b6" 
              strokeWidth={2}
              dot={{ fill: '#f472b6' }}
              name="Dew Point (°C)"
            />
            <Line 
              type="monotone" 
              dataKey="T_wb" 
              stroke="#fb923c" 
              strokeWidth={2}
              dot={{ fill: '#fb923c' }}
              name="Wet Bulb (°C)"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Chart 3: Entropy */}
      <div>
        <h3 style={{ 
          color: '#94a3b8', 
          marginBottom: '1rem',
          fontSize: '0.95rem'
        }}>
          Specific Entropy (s) per Sensor — kJ/kg·K
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="name" stroke="#475569" />
            <YAxis stroke="#475569" />
            <Tooltip 
              contentStyle={{ 
                background: '#1e293b', 
                border: '1px solid #334155',
                borderRadius: '8px'
              }} 
            />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="s" 
              stroke="#4ade80" 
              strokeWidth={2}
              dot={{ fill: '#4ade80' }}
              name="Entropy s (kJ/kg·K)"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Summary Table */}
      <div>
        <h3 style={{ 
          color: '#94a3b8', 
          marginBottom: '1rem',
          fontSize: '0.95rem'
        }}>
          Full Results Table
        </h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ 
            width: '100%', 
            borderCollapse: 'collapse',
            fontSize: '0.85rem'
          }}>
            <thead>
              <tr style={{ background: '#0f172a' }}>
                {['Sensor', 'T (°C)', 'RH', 'h (kJ/kg)', 
                  's (kJ/kg·K)', 'T_dew (°C)', 'T_wb (°C)', 
                  'ω (kg/kg)', 'v (m³/kg)'].map(col => (
                  <th key={col} style={{ 
                    padding: '0.75rem', 
                    textAlign: 'left',
                    color: '#475569',
                    borderBottom: '1px solid #334155'
                  }}>
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {displayResults.slice(0, 100).map((r, i) => (
                <tr key={i} style={{ 
                  borderBottom: '1px solid #1e293b',
                  background: i % 2 === 0 ? '#0f172a' : '#1e293b'
                }}>
                  <td style={{ padding: '0.75rem', color: '#38bdf8' }}>{r.sensor_id}</td>
                  <td style={{ padding: '0.75rem' }}>{r.T}</td>
                  <td style={{ padding: '0.75rem' }}>{r.RH}</td>
                  <td style={{ padding: '0.75rem', color: '#38bdf8' }}>{r.h}</td>
                  <td style={{ padding: '0.75rem', color: '#4ade80' }}>{r.s}</td>
                  <td style={{ padding: '0.75rem', color: '#f472b6' }}>{r.T_dew}</td>
                  <td style={{ padding: '0.75rem', color: '#fb923c' }}>{r.T_wb}</td>
                  <td style={{ padding: '0.75rem' }}>{r.omega}</td>
                  <td style={{ padding: '0.75rem' }}>{r.v}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Charts