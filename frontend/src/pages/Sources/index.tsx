import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/client'
import './Sources.css'

export default function Sources() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ name: '', source_type: 'hn', persona_id: 1, url: '', config: '{}' })

  const { data: sources = [] } = useQuery({
    queryKey: ['sources'],
    queryFn: () => api.get('/sources').then((r) => r.data),
  })

  const { data: personas = [] } = useQuery({
    queryKey: ['personas'],
    queryFn: () => api.get('/personas').then((r) => r.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => api.post('/sources', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sources'] })
      setShowForm(false)
      setForm({ name: '', source_type: 'hn', persona_id: 1, url: '', config: '{}' })
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => api.delete(`/sources/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['sources'] }),
  })

  const toggleMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: number; is_active: boolean }) =>
      api.put(`/sources/${id}`, { is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['sources'] }),
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    let config = {}
    try { config = JSON.parse(form.config) } catch { /* default empty */ }
    createMutation.mutate({ ...form, config })
  }

  return (
    <div className="sources-page">
      <div className="page-header">
        <h1>Sources</h1>
        <button className="btn btn-primary" onClick={() => setShowForm(true)}>
          + Add Source
        </button>
      </div>

      {showForm && (
        <div className="card form-card">
          <h3>Add New Source</h3>
          <form onSubmit={handleSubmit} className="source-form">
            <div className="form-row">
              <div className="form-group">
                <label>Name</label>
                <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
              </div>
              <div className="form-group">
                <label>Type</label>
                <select value={form.source_type} onChange={(e) => setForm({ ...form, source_type: e.target.value })}>
                  <option value="hn">Hacker News</option>
                  <option value="reddit">Reddit</option>
                  <option value="rss">RSS Feed</option>
                  <option value="producthunt">Product Hunt</option>
                  <option value="indiehackers">Indie Hackers</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Persona</label>
                <select value={form.persona_id} onChange={(e) => setForm({ ...form, persona_id: Number(e.target.value) })}>
                  {personas.map((p: any) => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>URL (optional)</label>
                <input value={form.url} onChange={(e) => setForm({ ...form, url: e.target.value })} placeholder="https://..." />
              </div>
            </div>
            <div className="form-group">
              <label>Config (JSON)</label>
              <textarea value={form.config} onChange={(e) => setForm({ ...form, config: e.target.value })} rows={3} />
            </div>
            <div className="form-actions">
              <button type="button" className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="btn btn-primary">Create Source</button>
            </div>
          </form>
        </div>
      )}

      <div className="card">
        {sources.length === 0 ? (
          <p className="empty-text">No sources configured. Add your first source to get started.</p>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Status</th>
                <th>Name</th>
                <th>Type</th>
                <th>Health</th>
                <th>Last Fetched</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {sources.map((s: any) => (
                <tr key={s.id}>
                  <td>
                    <label className="toggle">
                      <input
                        type="checkbox"
                        checked={s.is_active}
                        onChange={() => toggleMutation.mutate({ id: s.id, is_active: !s.is_active })}
                      />
                      <span className="toggle-slider" />
                    </label>
                  </td>
                  <td className="source-name-cell">{s.name}</td>
                  <td><span className="badge badge-info">{s.source_type}</span></td>
                  <td><span className={`health-dot health-${s.health_status}`} /></td>
                  <td className="text-muted">{s.last_fetched_at ? new Date(s.last_fetched_at).toLocaleString() : 'Never'}</td>
                  <td>
                    <button className="btn btn-danger btn-sm" onClick={() => deleteMutation.mutate(s.id)}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
