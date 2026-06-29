export interface Job {
  id: number
  persona_id: number | null
  job_type: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'
  started_at: string | null
  completed_at: string | null
  error_message: string | null
  steps_completed: string[] | null
  created_at: string
}
