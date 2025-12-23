import React, { useState } from 'react'
import axios from 'axios'
import '../styles/neubrutalism.css'

const ChatInterface = ({ onResults, onLoading }) => {
  const [message, setMessage] = useState('')
  const [conversationHistory, setConversationHistory] = useState([])
  const [isLoading, setIsLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!message.trim() || isLoading) return

    const userMessage = message.trim()
    setMessage('')
    setIsLoading(true)
    onLoading(true)

    // Add user message to history
    const updatedHistory = [
      ...conversationHistory,
      { role: 'user', content: userMessage }
    ]
    setConversationHistory(updatedHistory)

    try {
      const response = await axios.post('http://localhost:8001/api/chat', {
        message: userMessage,
        conversation_history: updatedHistory
      })

      // Add assistant response to history
      const newHistory = [
        ...updatedHistory,
        { role: 'assistant', content: response.data.message }
      ]
      setConversationHistory(newHistory)

      // Pass results to parent
      onResults(response.data)
    } catch (error) {
      console.error('Error:', error)
      
      // Handle different error types
      let errorMessage = 'Failed to process your request. Please try again.'
      
      if (error.response) {
        // Server responded with error
        errorMessage = error.response.data?.detail || error.response.data?.message || `Server error: ${error.response.status}`
      } else if (error.request) {
        // Request made but no response
        errorMessage = 'Unable to connect to the server. Please check if the backend is running.'
      } else {
        // Error setting up request
        errorMessage = error.message || 'An unexpected error occurred.'
      }
      
      // Add error to history
      const newHistory = [
        ...updatedHistory,
        { role: 'assistant', content: `⚠️ Error: ${errorMessage}` }
      ]
      setConversationHistory(newHistory)

      onResults({
        message: errorMessage,
        skills_executed: [],
        results: {},
        follow_up_questions: []
      })
    } finally {
      setIsLoading(false)
      onLoading(false)
    }
  }

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {conversationHistory.length === 0 && (
          <div className="welcome-message">
            <p>👋 Welcome! Tell me about the business or non-profit you want to start, and I'll help you find:</p>
            <ul>
              <li>📚 Mentors and advisors</li>
              <li>📄 Business registration forms</li>
              <li>🏭 Suppliers and vendors</li>
              <li>💰 Grant opportunities</li>
              <li>🛡️ Neighborhood safety information</li>
            </ul>
            <p><strong>Example:</strong> "I want to start a coffee shop in San Francisco"</p>
          </div>
        )}
        {conversationHistory.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <div className="message-content">
              {msg.content}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message assistant">
            <div className="message-content loading">
              <span className="loading-dots">Processing your request...</span>
            </div>
          </div>
        )}
      </div>
      <form className="chat-input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          className="chat-input"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Describe your business idea and location..."
          disabled={isLoading}
        />
        <button 
          type="submit" 
          className="chat-submit-btn"
          disabled={isLoading || !message.trim()}
        >
          {isLoading ? 'Sending...' : 'Send'}
        </button>
      </form>
    </div>
  )
}

export default ChatInterface

