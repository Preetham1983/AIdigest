import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import api from '../../api/client'
import './Dashboard.css'

export default function Dashboard() {
  const navigate = useNavigate()

  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: () => api.get('/health').then((r) => r.data),
    refetchInterval: 30000,
  })

  const { data: digests = [] } = useQuery({
    queryKey: ['digests'],
    queryFn: () => api.get('/digests?limit=10').then((r) => r.data),
  })

  const { data: sources = [] } = useQuery({
    queryKey: ['sources'],
    queryFn: () => api.get('/sources').then((r) => r.data),
  })

  const { data: jobs = [] } = useQuery({
    queryKey: ['jobs'],
    queryFn: () => api.get('/pipeline/jobs').then((r) => r.data),
  })

  const handleRunPipeline = async () => {
    await api.post('/pipeline/run', {})
  }

  const healthySources = sources.filter((s: any) => s.health_status === 'healthy').length
  const latestJob = jobs[0]

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Dashboard</h1>
        <button className="btn btn-primary" onClick={handleRunPipeline}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polygon points="5,3 19,12 5,21" fill="currentColor" />
          </svg>
          Run Pipeline
        </button>
      </div>

      <div className="stats-grid">
        <div className="card stat-card">
          <div className="stat-icon stat-icon-blue">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <div className="stat-content">
            <span className="stat-value">{digests.length}</span>
            <span className="stat-label">Total Digests</span>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-icon stat-icon-green">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M5 12h14M12 5l7 7-7 7" />
            </svg>
          </div>
          <div className="stat-content">
            <span className="stat-value">{healthySources}/{sources.length}</span>
            <span className="stat-label">Sources Healthy</span>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-icon stat-icon-purple">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" />
              <path d="M12 6v6l4 2" />
            </svg>
          </div>
          <div className="stat-content">
            <span className="stat-value">{latestJob?.status || 'idle'}</span>
            <span className="stat-label">Pipeline Status</span>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-icon stat-icon-orange">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>
          </div>
          <div className="stat-content">
            <span className={`stat-value ${health?.ollama === 'ready' ? 'text-success' : 'text-error'}`}>
              {health?.ollama || 'checking...'}
            </span>
            <span className="stat-label">Ollama Status</span>
          </div>
        </div>
      </div>

      <div className="dashboard-grid">
        <div className="card">
          <h2>Recent Digests</h2>
          {digests.length === 0 ? (
            <p className="empty-text">No digests yet. Run the pipeline to generate your first digest.</p>
          ) : (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Title</th>
                  <th>Articles</th>
                  <th>Date</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {digests.map((d: any) => (
                  <tr key={d.id} onClick={() => navigate(`/digests/${d.id}`)} className="clickable-row">
                    <td>{d.title}</td>
                    <td>{d.article_count}</td>
                    <td>{new Date(d.generated_at).toLocaleDateString()}</td>
                    <td>
                      <span className={`badge ${d.is_delivered ? 'badge-success' : 'badge-info'}`}>
                        {d.is_delivered ? 'Delivered' : 'Generated'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        <div className="card">
          <h2>Source Health</h2>
          {sources.length === 0 ? (
            <p className="empty-text">No sources configured yet.</p>
          ) : (
            <div className="source-health-grid">
              {sources.map((s: any) => (
                <div key={s.id} className="source-health-item">
                  <span className={`health-dot health-${s.health_status}`} />
                  <span className="source-name">{s.name}</span>
                  <span className="source-type">{s.source_type}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
