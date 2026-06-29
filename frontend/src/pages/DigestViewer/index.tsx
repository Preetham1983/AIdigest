import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/client'
import './DigestViewer.css'

export default function DigestViewer() {
  const { id } = useParams()
  const navigate = useNavigate()

  const { data: digest, isLoading } = useQuery({
    queryKey: ['digest', id],
    queryFn: () => api.get(`/digests/${id}`).then((r) => r.data),
    enabled: !!id,
  })

  if (isLoading) {
    return <div className="loading">Loading digest...</div>
  }

  if (!digest) {
    return <div className="empty-text">Digest not found</div>
  }

  return (
    <div className="digest-viewer">
      <div className="digest-header">
        <button className="btn btn-secondary btn-sm" onClick={() => navigate('/dashboard')}>
          &larr; Back
        </button>
        <div className="digest-meta">
          <h1>{digest.title}</h1>
          <div className="digest-info">
            <span>{digest.article_count} articles</span>
            <span>&middot;</span>
            <span>{new Date(digest.generated_at).toLocaleDateString()}</span>
            <span className={`badge ${digest.is_delivered ? 'badge-success' : 'badge-info'}`}>
              {digest.is_delivered ? 'Delivered' : 'Generated'}
            </span>
          </div>
        </div>
      </div>

      <div className="digest-sections">
        {digest.sections?.length > 0 ? (
          digest.sections.map((section: any) => (
            <div key={section.id} className="card digest-section">
              <h2>{section.cluster_label}</h2>
              <p className="section-summary">{section.summary}</p>
            </div>
          ))
        ) : (
          <div className="card">
            <p className="empty-text">No sections in this digest.</p>
            {digest.text_content && (
              <pre className="digest-text-content">{digest.text_content}</pre>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
