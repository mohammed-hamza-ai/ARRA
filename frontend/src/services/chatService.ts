export interface ChatSource {
  title: string
  url: string
  source_type: string
  source_metadata?: Record<string, unknown>
}

interface ChatCallbacks {
  onStatus: (message: string) => void
  onToken: (token: string) => void
  onSources: (sources: ChatSource[]) => void
  onDone: (assistantMessageId: string) => void
}

export async function streamChatMessage(
  conversationId: string,
  message: string,
  callbacks: ChatCallbacks
): Promise<void> {
  const response = await fetch('/api/chat/stream', {
    method: 'POST',
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      conversation_id: conversationId,
      message,
    }),
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => null)
    throw new Error(errorData?.detail || 'Failed to send message')
  }

  if (!response.body) {
    throw new Error('Streaming is not supported by this response')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()

  let buffer = ''
  let completed = false

  try {
    while (true) {
      const { value, done } = await reader.read()

      if (done) break

      buffer += decoder.decode(value, { stream: true })

      const events = buffer.split(/\r?\n\r?\n/)
      buffer = events.pop() || ''

      for (const eventBlock of events) {
        const lines = eventBlock.split(/\r?\n/)
        const event = lines.find((line) => line.startsWith('event:'))
        const data = lines
          .filter((line) => line.startsWith('data:'))
          .map((line) => line.slice(5).trim())
          .join('\n')

        if (!event || !data) continue

        const eventType = event.slice(6).trim()
        const payload = JSON.parse(data)

        switch (eventType) {
          case 'status':
            callbacks.onStatus(payload.message)
            break

          case 'token':
            callbacks.onToken(payload.token)
            break

          case 'sources':
            callbacks.onSources(payload)
            break

          case 'done':
            completed = true
            callbacks.onDone(payload.assistant_message_id)
            break

          case 'error':
            throw new Error(payload.message || 'Response generation failed')
        }
      }

      if (completed) break
    }

    if (!completed) {
      throw new Error('Connection interrupted before the response completed.')
    }
  } finally {
    await reader.cancel().catch(() => {})
  }
}