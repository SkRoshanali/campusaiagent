import { useState, useEffect, useRef } from 'react'
import { apiStream } from '../api/client'
import { useAuthStore } from '../store/authStore'
import Navbar from '../components/Navbar'
import './Chat.css'
import { Send } from 'lucide-react'

export default function Chat() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSendMessage = async (e) => {
    e.preventDefault()
    if (!input.trim()) return

    const userMessage = { role: 'user', content: input }
    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      console.log('[Chat] Sending message:', input);
      const response = await apiStream('/chat/message', {
        method: 'POST',
        body: { content: input },
      })

      console.log('[Chat] Got response, starting to read stream...');
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let assistantMessage = { role: 'assistant', content: '' }
      let messageAdded = false

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value, { stream: true })
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const jsonStr = line.slice(6).trim()
              if (jsonStr) {
                const data = JSON.parse(jsonStr)
                if (data.text) {
                  assistantMessage.content += data.text
                  
                  if (!messageAdded) {
                    setMessages((prev) => [...prev, { ...assistantMessage }])
                    messageAdded = true
                  } else {
                    setMessages((prev) => {
                      const updated = [...prev]
                      const lastIdx = updated.length - 1
                      if (updated[lastIdx]?.role === 'assistant') {
                        updated[lastIdx] = { ...assistantMessage }
                      }
                      return updated
                    })
                  }
                }
              }
            } catch (e) {
              // Parse error, skip
              console.debug('Parse error:', e.message)
            }
          }
        }
      }
      console.log('[Chat] Stream complete, final message:', assistantMessage.content);
    } catch (err) {
      console.error('Chat error:', err);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${err.message || 'Unable to connect to chat service.'}` },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="chat">
      <Navbar />

      <main className="chat-main">
        <div className="chat-container">
          <div className="chat-header">
            <h1>AI Learning Mentor</h1>
            <p>Get help with your learning journey</p>
          </div>

          <div className="messages-container">
            {messages.length === 0 && (
              <div className="empty-state">
                <h2>Start Your Conversation</h2>
                <p>Ask me anything about your problems, courses, or learning progress!</p>
                <div className="suggestions">
                  <button onClick={() => setInput('What should I solve next?')}>
                    What should I solve next?
                  </button>
                  <button onClick={() => setInput('How am I doing in my current course?')}>
                    How am I doing?
                  </button>
                  <button onClick={() => setInput('Can you explain arrays?')}>
                    Explain a topic
                  </button>
                </div>
              </div>
            )}

            {messages.map((msg, idx) => (
              <div key={idx} className={`message message-${msg.role}`}>
                <div className="message-content">
                  {msg.content}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message message-assistant">
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span><span></span><span></span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          <form onSubmit={handleSendMessage} className="chat-input-form">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your message..."
              disabled={loading}
              className="chat-input"
            />
            <button type="submit" disabled={loading || !input.trim()} className="btn btn-send">
              <Send size={20} />
            </button>
          </form>
        </div>
      </main>
    </div>
  )
}
