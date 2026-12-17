import { useState, type FormEvent } from 'react'

interface ChatInputProps {
  onSend: (message: string) => void
  disabled?: boolean
}

function ChatInput({ onSend, disabled = false }: ChatInputProps) {
  const [message, setMessage] = useState('')

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const trimmedMessage = message.trim()

    if (!trimmedMessage || disabled) return

    onSend(trimmedMessage)
    setMessage('')
  }

  return (
    <form className="chat-input-container" onSubmit={handleSubmit}>
      <textarea
        value={message}
        onChange={(event) => setMessage(event.target.value)}
        placeholder="Ask ARRA anything..."
        rows={1}
        disabled={disabled}
      />

      <button
        type="submit"
        disabled={!message.trim() || disabled}
      >
        Send
      </button>
    </form>
  )
}

export default ChatInput