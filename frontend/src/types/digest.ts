export interface Digest {
  id: number
  persona_id: number
  title: string
  generated_at: string
  article_count: number
  is_delivered: boolean
  html_content?: string
  text_content?: string
  sections?: DigestSection[]
}

export interface DigestSection {
  id: number
  cluster_label: string
  summary: string
  sort_order: number
}
