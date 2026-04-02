import type { AskResponse, DocumentInfo, HealthResponse } from './types'

export async function askQuestion(question: string): Promise<AskResponse> {
  const response = await fetch('/api/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })

  if (!response.ok) {
    throw new Error(`Ошибка запроса: ${response.status}`)
  }
  return response.json()
}

export async function getDocuments(): Promise<DocumentInfo[]> {
  const response = await fetch('/api/documents')
  if (!response.ok) {
    throw new Error(`Не удалось загрузить документы: ${response.status}`)
  }
  return response.json()
}

export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch('/api/health')
  if (!response.ok) {
    throw new Error(`Не удалось проверить статус: ${response.status}`)
  }
  return response.json()
}
