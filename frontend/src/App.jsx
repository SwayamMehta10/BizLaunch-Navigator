import React, { useState } from 'react'
import ChatInterface from './components/ChatInterface'
import ResultsDisplay from './components/ResultsDisplay'
import './styles/neubrutalism.css'

function App() {
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleResults = (newResults) => {
    setResults(newResults)
  }

  const handleLoading = (isLoading) => {
    setLoading(isLoading)
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1 className="app-title">BizLaunch Navigator</h1>
        <p className="app-subtitle">Your AI-powered guide to starting a small business or non-profit</p>
      </header>
      <main className="app-main">
        <ChatInterface 
          onResults={handleResults} 
          onLoading={handleLoading}
        />
        {results && <ResultsDisplay results={results} />}
      </main>
    </div>
  )
}

export default App

