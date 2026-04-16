import React, { useState, useEffect, useRef } from 'react';

const VoiceInterface = () => {
    const [isListening, setIsListening] = useState(false);
    const [messages, setMessages] = useState([]);
    const ws = useRef(null);
    const recognition = useRef(null);

    useEffect(() => {
        // Connect to WebSocket
        ws.current = new WebSocket('ws://localhost:8000/ws/chat');
        
        ws.current.onopen = () => {
            console.log("WebSocket Connected");
        };

        ws.current.onmessage = (event) => {
            const agentResponse = event.data;
            setMessages(prev => [...prev, { text: agentResponse, sender: 'agent' }]);
            speakText(agentResponse);
        };

        return () => {
            if (ws.current) {
                ws.current.close();
            }
        };
    }, []);

    useEffect(() => {
        // Initialize Web Speech API
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition.current = new SpeechRecognition();
            recognition.current.continuous = false;
            recognition.current.interimResults = false;
            recognition.current.lang = 'en-US';

            recognition.current.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                setMessages(prev => [...prev, { text: transcript, sender: 'user' }]);
                
                // Send to backend
                if (ws.current && ws.current.readyState === WebSocket.OPEN) {
                    ws.current.send(transcript);
                }
            };

            recognition.current.onerror = (event) => {
                console.error("Speech recognition error", event.error);
                setIsListening(false);
            };

            recognition.current.onend = () => {
                setIsListening(false);
            };
        } else {
            console.warn("Web Speech API not supported in this browser.");
        }
    }, []);

    const toggleListening = () => {
        if (isListening) {
            recognition.current?.stop();
        } else {
            // Cut off the agent if it is currently speaking!
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
            }
            recognition.current?.start();
            setIsListening(true);
        }
    };

    const speakText = (text) => {
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(text);
            const voices = window.speechSynthesis.getVoices();
            // Try to pick a natural-sounding english voice
            utterance.voice = voices.find(v => v.lang.includes('en-US') && v.name.includes('Google')) || voices[0];
            utterance.rate = 1.0;
            
            // Automatically turn the microphone back on after speaking
            utterance.onend = () => {
                setTimeout(() => {
                    try {
                        recognition.current?.start();
                        setIsListening(true);
                    } catch (e) {
                        // Ignore if already listening
                    }
                }, 500); // 500ms delay to prevent picking up its own echo
            };

            window.speechSynthesis.speak(utterance);
        }
    };

    return (
        <div className="voice-container">
            <button 
                className={`mic-button ${isListening ? 'active' : ''}`}
                onClick={toggleListening}
                title={isListening ? "Stop listening" : "Start listening"}
            >
                <div className="ripple"></div>
                <div className="ripple"></div>
                <div className="ripple"></div>
                <svg className="mic-icon" viewBox="0 0 24 24">
                    <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5-3c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                </svg>
            </button>
            <p style={{marginTop: '-1rem', color: isListening ? '#ef4444' : '#94a3b8', fontWeight: isListening ? '600' : '400'}}>
                {isListening ? 'Listening...' : 'Tap to speak'}
            </p>

            <div className="chat-log">
                {messages.map((msg, index) => (
                    <div key={index} className={`log-entry ${msg.sender}`}>
                        <strong>{msg.sender === 'user' ? 'You' : 'Agent'}:</strong> {msg.text}
                    </div>
                ))}
            </div>
        </div>
    );
};

export default VoiceInterface;
