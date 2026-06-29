export interface Persona {
  id: number
  name: string
  slug: string
  description: string | null
  config: Record<string, any>
  is_active: boolean
  created_at: string
  updated_at: string
}
