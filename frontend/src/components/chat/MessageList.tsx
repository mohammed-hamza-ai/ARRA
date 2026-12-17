import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'


export interface MessageSource {
  title: string
  url: string
  source_type: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: MessageSource[]
}

interface MessageListProps {
  messages: Message[]
}

function MessageList({ messages }: MessageListProps) {
  return (
    <div className="message-list">
      {messages.map((message) => (
        <div
          key={message.id}
          className={`message ${message.role}`}
        >
          <div className="message-role">
            {message.role === 'user' ? 'You' : 'ARRA'}
          </div>

          <div className="message-content markdown-content">
            {message.role === 'assistant' ? (
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            ) : (
              message.content
            )}
          </div>

          {message.sources && message.sources.length > 0 && (
            <div className="message-sources">
              <h4>Sources</h4>

              {message.sources.map((source, index) => (
                <a
                  key={`${source.url}-${index}`}
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {index + 1}. {source.title}
                </a>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

export default MessageList