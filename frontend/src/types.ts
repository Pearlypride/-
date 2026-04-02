export type Citation = {
  document_name: string
  clause?: string | null
  section?: string | null
  page?: number | null
  text: string
}

export type AskResponse = {
  answer: string
  citations: Citation[]
}

export type DocumentInfo = {
  document_name: string
  chunks_count: number
}

export type HealthResponse = {
  status: string
  ollama_ok: boolean
  chroma_ok: boolean
}
