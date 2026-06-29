import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/client'
import './Settings.css'

export default function Settings() {
  const queryClient = useQueryClient()
  const [activeTab, setActiveTab] = useState<'delivery' | 'schedule'>('delivery')
  const [channelForm, setChannelForm] = useState({ persona_id: 1, channel_type: 'email', config: '{}' })

  const { data: channels = [] } = useQuery({
    queryKey: ['delivery-channels'],
    queryFn: () => api.get('/delivery/channels').then((r) => r.data),
  })

  const { data: schedule } = useQuery({
    queryKey: ['schedule'],
    queryFn: () => api.get('/pipeline/schedule').then((r) => r.data),
  })

  const { data: personas = [] } = useQuery({
    queryKey: ['personas'],
    queryFn: () => api.get('/personas').then((r) => r.data),
  })

  const [cronValue, setCronValue] = useState(schedule?.cron || '0 7 * * *')

  const createChannelMutation = useMutation({
    mutationFn: (data: any) => api.post('/delivery/channels', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['delivery-channels'] }),
  })

  const updateScheduleMutation = useMutation({
    mutationFn: (cron: string) => api.put('/pipeline/schedule', { cron }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['schedule'] }),
  })

  const handleAddChannel = (e: React.FormEvent) => {
    e.preventDefault()
    let config = {}
    try { config = JSON.parse(channelForm.config) } catch { /* empty */ }
    createChannelMutation.mutate({ ...channelForm, config })
  }

  return (
    <div className="settings-page">
      <h1>Settings</h1>

      <div className="settings-tabs">
        <button
          className={`tab ${activeTab === 'delivery' ? 'active' : ''}`}
          onClick={() => setActiveTab('delivery')}
        >
          Delivery Channels
        </button>
        <button
          className={`tab ${activeTab === 'schedule' ? 'active' : ''}`}
          onClick={() => setActiveTab('schedule')}
        >
          Schedule
        </button>
      </div>

      {activeTab === 'delivery' && (
        <div className="settings-section">
          <div className="card form-card">
            <h3>Add Delivery Channel</h3>
            <form onSubmit={handleAddChannel} className="channel-form">
              <div className="form-row">
                <div className="form-group">
                  <label>Channel Type</label>
                  <select value={channelForm.channel_type} onChange={(e) => setChannelForm({ ...channelForm, channel_type: e.target.value })}>
                    <option value="email">Email (SMTP)</option>
                    <option value="telegram">Telegram</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Persona</label>
                  <select value={channelForm.persona_id} onChange={(e) => setChannelForm({ ...channelForm, persona_id: Number(e.target.value) })}>
                    {personas.map((p: any) => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="form-group">
                <label>Config (JSON)</label>
                <textarea
                  value={channelForm.config}
                  onChange={(e) => setChannelForm({ ...channelForm, config: e.target.value })}
                  rows={4}
                  placeholder={channelForm.channel_type === 'email'
                    ? '{"smtp_host": "smtp.gmail.com", "smtp_port": 587, "smtp_user": "", "smtp_password": "", "to_address": ""}'
                    : '{"bot_token": "", "chat_id": ""}'
                  }
                />
              </div>
              <div className="form-actions">
                <button type="submit" className="btn btn-primary">Add Channel</button>
              </div>
            </form>
          </div>

          <div className="card">
            <h3>Configured Channels</h3>
            {channels.length === 0 ? (
              <p className="empty-text">No delivery channels configured.</p>
            ) : (
              <div className="channels-list">
                {channels.map((ch: any) => (
                  <div key={ch.id} className="channel-item">
                    <span className={`badge ${ch.is_active ? 'badge-success' : 'badge-warning'}`}>
                      {ch.channel_type}
                    </span>
                    <span className="channel-persona">Persona #{ch.persona_id}</span>
                    <span className={`badge ${ch.is_active ? 'badge-success' : 'badge-error'}`}>
                      {ch.is_active ? 'Active' : 'Disabled'}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {activeTab === 'schedule' && (
        <div className="settings-section">
          <div className="card">
            <h3>Pipeline Schedule</h3>
            <p className="schedule-description">
              Configure when the digest pipeline runs automatically. Uses cron syntax.
            </p>
            <div className="schedule-form">
              <div className="form-group">
                <label>Cron Expression</label>
                <input
                  value={cronValue}
                  onChange={(e) => setCronValue(e.target.value)}
                  placeholder="0 7 * * *"
                />
                <small className="form-hint">Format: minute hour day-of-month month day-of-week</small>
              </div>
              <button
                className="btn btn-primary"
                onClick={() => updateScheduleMutation.mutate(cronValue)}
              >
                Update Schedule
              </button>
            </div>
            <div className="cron-presets">
              <span className="preset-label">Presets:</span>
              <button className="btn btn-secondary btn-sm" onClick={() => setCronValue('0 7 * * *')}>Daily 7am</button>
              <button className="btn btn-secondary btn-sm" onClick={() => setCronValue('0 7 * * 1-5')}>Weekdays 7am</button>
              <button className="btn btn-secondary btn-sm" onClick={() => setCronValue('0 */6 * * *')}>Every 6h</button>
              <button className="btn btn-secondary btn-sm" onClick={() => setCronValue('0 9,18 * * *')}>9am & 6pm</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
