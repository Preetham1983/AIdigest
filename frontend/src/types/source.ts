export interface Source {
  id: number
  persona_id: number
  name: string
  source_type: string
  url: string | null
  config: Record<string, any>
  is_active: boolean
  last_fetched_at: string | null
  health_status: string
  created_at: string
  updated_at: string
}
