import React, { useState } from 'react'
import './index.css'
import VoiceInterface from './components/VoiceInterface'

function App() {
  return (
    <div className="app-container">
      <h1 className="title">Voice-Native Dev Agent</h1>
      <p className="subtitle">Your AI pair programmer, just a word away.</p>
      
      <div className="glass-panel">
        <VoiceInterface />
      </div>
    </div>
  )
}

export default App
