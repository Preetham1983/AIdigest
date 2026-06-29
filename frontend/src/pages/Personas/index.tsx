import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/client'
import './Personas.css'

export default function Personas() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ name: '', slug: '', description: '', config: '{}' })

  const { data: personas = [] } = useQuery({
    queryKey: ['personas'],
    queryFn: () => api.get('/personas').then((r) => r.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => api.post('/personas', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['personas'] })
      setShowForm(false)
      setForm({ name: '', slug: '', description: '', config: '{}' })
    },
  })

  const toggleMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: number; is_active: boolean }) =>
      api.put(`/personas/${id}`, { is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['personas'] }),
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    let config = {}
    try { config = JSON.parse(form.config) } catch { /* default empty */ }
    createMutation.mutate({ ...form, config })
  }

  return (
    <div className="personas-page">
      <div className="page-header">
        <h1>Personas</h1>
        <button className="btn btn-primary" onClick={() => setShowForm(true)}>
          + Add Persona
        </button>
      </div>

      {showForm && (
        <div className="card form-card">
          <h3>Create New Persona</h3>
          <form onSubmit={handleSubmit} className="persona-form">
            <div className="form-row">
              <div className="form-group">
                <label>Name</label>
                <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="e.g. GENAI_NEWS" required />
              </div>
              <div className="form-group">
                <label>Slug</label>
                <input value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} placeholder="e.g. genai_news" required />
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} rows={2} placeholder="What this persona focuses on..." />
            </div>
            <div className="form-group">
              <label>Config (JSON)</label>
              <textarea value={form.config} onChange={(e) => setForm({ ...form, config: e.target.value })} rows={4} placeholder='{"keywords": ["ai", "llm"], "min_engagement": 10}' />
            </div>
            <div className="form-actions">
              <button type="button" className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="btn btn-primary">Create Persona</button>
            </div>
          </form>
        </div>
      )}

      <div className="personas-grid">
        {personas.length === 0 ? (
          <div className="card">
            <p className="empty-text">No personas configured. Create your first persona to define a digest profile.</p>
          </div>
        ) : (
          personas.map((p: any) => (
            <div key={p.id} className="card persona-card">
              <div className="persona-card-header">
                <h3>{p.name}</h3>
                <label className="toggle">
                  <input
                    type="checkbox"
                    checked={p.is_active}
                    onChange={() => toggleMutation.mutate({ id: p.id, is_active: !p.is_active })}
                  />
                  <span className="toggle-slider" />
                </label>
              </div>
              <p className="persona-slug">{p.slug}</p>
              {p.description && <p className="persona-desc">{p.description}</p>}
              <div className="persona-config">
                <code>{JSON.stringify(p.config, null, 2)}</code>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
