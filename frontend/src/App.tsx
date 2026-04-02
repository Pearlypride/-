import { FormEvent, useEffect, useMemo, useState } from 'react'

import { askQuestion, getDocuments, getHealth } from './api'
import type { Citation, DocumentInfo, HealthResponse } from './types'

type ChatMessage = {
  role: 'user' | 'assistant'
  text: string
  citations?: Citation[]
}

export function App() {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [documents, setDocuments] = useState<DocumentInfo[]>([])
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    void refreshMeta()
  }, [])

  const totalChunks = useMemo(
    () => documents.reduce((acc, doc) => acc + doc.chunks_count, 0),
    [documents],
  )

  async function refreshMeta() {
    try {
      const [healthRes, docsRes] = await Promise.all([getHealth(), getDocuments()])
      setHealth(healthRes)
      setDocuments(docsRes)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Неизвестная ошибка')
    }
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const trimmed = question.trim()
    if (!trimmed || loading) {
      return
    }

    setMessages((prev) => [...prev, { role: 'user', text: trimmed }])
    setQuestion('')
    setLoading(true)
    setError(null)

    try {
      const answer = await askQuestion(trimmed)
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: answer.answer,
          citations: answer.citations,
        },
      ])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при генерации ответа')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="page">
      <header className="panel status-panel">
        <div>
          <h1>Archi Norm AI</h1>
          <p>Локальный ассистент по СНиП РК / СП РК / ГОСТ</p>
        </div>
        <button onClick={() => void refreshMeta()} className="secondary-btn" type="button">
          Обновить статус
        </button>
      </header>

      <section className="panel meta-grid">
        <article>
          <h2>Состояние API</h2>
          <p>Статус: {health?.status ?? '—'}</p>
          <p>Ollama: {health?.ollama_ok ? 'доступен' : 'нет'}</p>
          <p>ChromaDB: {health?.chroma_ok ? 'доступна' : 'нет'}</p>
        </article>
        <article>
          <h2>Индексация</h2>
          <p>Документов: {documents.length}</p>
          <p>Чанков: {totalChunks}</p>
          <ul>
            {documents.slice(0, 5).map((doc) => (
              <li key={doc.document_name}>
                {doc.document_name} ({doc.chunks_count})
              </li>
            ))}
          </ul>
        </article>
      </section>

      <section className="panel chat-panel">
        <div className="chat-log">
          {messages.length === 0 && <p className="empty">Задайте вопрос по нормам, чтобы начать диалог.</p>}
          {messages.map((message, index) => (
            <article key={`${message.role}-${index}`} className={`bubble ${message.role}`}>
              <p className="role">{message.role === 'user' ? 'Архитектор' : 'Ассистент'}</p>
              <p>{message.text}</p>
              {message.citations && message.citations.length > 0 && (
                <ul className="citations">
                  {message.citations.map((citation, cidx) => (
                    <li key={`${citation.document_name}-${cidx}`}>
                      <strong>{citation.document_name}</strong>
                      {citation.clause ? `, ${citation.clause}` : ''}
                      {citation.page ? `, стр. ${citation.page}` : ''}
                    </li>
                  ))}
                </ul>
              )}
            </article>
          ))}
        </div>

        <form className="chat-form" onSubmit={onSubmit}>
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            rows={3}
            placeholder="Например: какие требования по пожарной безопасности для эвакуационных выходов в жилых зданиях?"
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Генерация...' : 'Спросить'}
          </button>
        </form>
      </section>

      {error && <p className="error">Ошибка: {error}</p>}
    </main>
  )
}
