import { useCallback, useEffect, useState } from 'react'
import './App.css'

import ChatInput from './components/chat/ChatInput'
import MessageList, { type Message } from './components/chat/MessageList'
import TypingIndicator from './components/chat/TypingIndicator'

import { initializeSession } from './services/sessionService'
import {
  getConversations,
  createConversation,
  getConversationMessages,
  type Conversation,
} from './services/conversationService'
import { streamChatMessage } from './services/chatService'

function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null)

  const [isLoading, setIsLoading] = useState(false)
  const [isInitializing, setIsInitializing] = useState(true)
  const [status, setStatus] = useState('Ready')
  const [error, setError] = useState('')


  // Load a selected conversation
  const handleSelectConversation = useCallback(async (conversationId: string) => {
    try {
      setError('')

      const history = await getConversationMessages(conversationId)

      setMessages(history.map((message) => ({
        id: message.id,
        role: message.role,
        content: message.content,
        sources: message.sources,
      })))

      setActiveConversationId(conversationId)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversation')
    }
  }, [])
  // Initialize session and load conversations
  useEffect(() => {
    const initializeApp = async () => {
      try {
        await initializeSession()

        const conversationList = await getConversations()
        setConversations(conversationList)

        if (conversationList.length > 0) {
          await handleSelectConversation(conversationList[0].conversation_id)
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to initialize ARRA')
      } finally {
        setIsInitializing(false)
      }
    }

    initializeApp()
  }, [handleSelectConversation])

  // Create a new conversation
  const handleNewChat = async () => {
    if (isLoading) return

    try {
      setError('')

      const conversation = await createConversation()

      setConversations((previous) => [
        conversation,
        ...previous,
      ])

      setActiveConversationId(conversation.conversation_id)
      setMessages([])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create conversation')
    }
  }

  // Send a message and stream the response
  const handleSendMessage = async (content: string) => {
    if (isLoading) return

    try {
      setError('')
      setIsLoading(true)
      setStatus('Working...')

      let conversationId = activeConversationId

      // Create a conversation if none is selected
      if (!conversationId) {
        const conversation = await createConversation()

        conversationId = conversation.conversation_id
        setActiveConversationId(conversationId)

        setConversations((previous) => [
          conversation,
          ...previous,
        ])
      }

      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: 'user',
        content,
      }

      const assistantMessageId = crypto.randomUUID()

      const assistantMessage: Message = {
        id: assistantMessageId,
        role: 'assistant',
        content: '',
        sources: [],
      }

      setMessages((previous) => [
        ...previous,
        userMessage,
        assistantMessage,
      ])

      await streamChatMessage(
        conversationId,
        content,
        {
          onStatus: (message) => {
            setStatus(message)
          },

          onToken: (token) => {
            setMessages((previous) =>
              previous.map((message) =>
                message.id === assistantMessageId
                  ? { ...message, content: message.content + token }
                  : message
              )
            )
          },

          onSources: (sources) => {
            setMessages((previous) =>
              previous.map((message) =>
                message.id === assistantMessageId
                  ? {
                      ...message,
                      sources: [...(message.sources || []), ...sources],
                    }
                  : message
              )
            )
          },

          onDone: () => {
            setStatus('Ready')
          },
        }
      )

      // Refresh conversation list after completion
      const updatedConversations = await getConversations()
      setConversations(updatedConversations)

    } catch (err) {
      setMessages((previous) =>
        previous.filter(
          (message) => message.role !== 'assistant' || message.content !== ''
        )
      )
      setError(err instanceof Error ? err.message : 'Failed to send message')
    } finally {
      setIsLoading(false)
      setStatus('Ready')
    }
  }

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">A</div>
          <h2>ARRA</h2>
        </div>

        <button
          className="new-chat-button"
          onClick={handleNewChat}
          disabled={isLoading || isInitializing}
        >
          + New Chat
        </button>

        <div className="conversation-section">
          <p className="section-label">YOUR CONVERSATIONS</p>

          {conversations.length === 0 ? (
            <div className="empty-history">No conversations yet</div>
          ) : (
            conversations.map((conversation) => (
              <button
                key={conversation.conversation_id}
                className={`conversation-item ${
                  activeConversationId === conversation.conversation_id
                    ? 'active'
                    : ''
                }`}
                onClick={() =>
                  handleSelectConversation(conversation.conversation_id)
                }
                disabled={isLoading}
              >
                {conversation.title}
              </button>
            ))
          )}
        </div>

        <div className="sidebar-footer">
          <span>Agentic Research & Reasoning Assistant</span>
        </div>
      </aside>

      <main className="main-content">
        <header className="top-bar">
          <span>Research Workspace</span>

          <div className="status-indicator">
            <span className="status-dot"></span>
            {isInitializing ? 'Initializing...' : status}
          </div>
        </header>

        <div className="chat-area">
          {messages.length === 0 ? (
            <section className="welcome-section">
              <div className="welcome-icon">A</div>
              <h1>Welcome to ARRA</h1>

              <p>
                Your intelligent research companion.
                Ask questions, explore ideas, and discover
                insights backed by reliable sources.
              </p>

              <div className="welcome-hint">
                What would you like to research today?
              </div>
            </section>
          ) : (
            <MessageList messages={messages} />
          )}

          {isLoading && <TypingIndicator status={status}/>}

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}
        </div>

        <ChatInput
          onSend={handleSendMessage}
          disabled={isLoading || isInitializing}
        />
      </main>
    </div>
  )
}

export default App