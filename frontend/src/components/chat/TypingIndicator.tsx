interface TypingIndicatorProps {
  status: string
}

function TypingIndicator({ status }: TypingIndicatorProps) {
  return (
    <div className="typing-indicator">
      <span></span>
      <span></span>
      <span></span>
      <p>{status}</p>
    </div>
  )
}

export default TypingIndicator