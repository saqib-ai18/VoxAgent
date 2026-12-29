import { useEffect, useRef, useState } from 'react'
import './App.css'

function App() {
  const [isListening, setIsListening] = useState(false)
  const [isTranscribing, setIsTranscribing] = useState(false)
  const [transcription, setTranscription] = useState('')
  const [aiResponse, setAiResponse] = useState('')
  const [isThinking, setIsThinking] = useState(false)
  const [error, setError] = useState('')

    useEffect(() => {
    if (!aiResponse || !('speechSynthesis' in window)) {
      return
    }

    window.speechSynthesis.cancel()

    const utterance = new SpeechSynthesisUtterance(aiResponse)
    utterance.lang = 'en-US'

    window.speechSynthesis.speak(utterance)

    return () => {
      window.speechSynthesis.cancel()
    }
  }, [aiResponse])

  const recorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])

  const handleMicrophone = async () => {
    if (isListening) {
      recorderRef.current?.stop()
      return
    }

    setError('')
    setTranscription('')
    setAiResponse('')

    try {
      if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
        throw new Error('Your browser does not support audio recording.')
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      })

      const mimeType = [
        'audio/webm;codecs=opus',
        'audio/webm',
      ].find((type) => MediaRecorder.isTypeSupported(type))

      const recorder = new MediaRecorder(
        stream,
        mimeType ? { mimeType } : undefined,
      )

      chunksRef.current = []

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data)
        }
      }

      recorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop())

        setIsListening(false)
        setIsTranscribing(true)

        try {
          const audioBlob = new Blob(chunksRef.current, {
            type: recorder.mimeType,
          })

          const formData = new FormData()
          formData.append('file', audioBlob, 'recording.webm')

          const response = await fetch(
            'http://127.0.0.1:8000/transcribe',
            {
              method: 'POST',
              body: formData,
            },
          )

          const data = await response.json()

          if (!response.ok) {
            throw new Error(data.detail || 'Transcription failed.')
          }

          const message = (data.text || '').trim()

          setTranscription(message || 'No speech detected.')

          if (!message) {
            return
          }

          setIsThinking(true)

          try {
            const chatResponse = await fetch(
              'http://127.0.0.1:8000/chat',
              {
                method: 'POST',
                headers: {
                  'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message }),
              },
            )

            const chatData = await chatResponse.json()

            if (!chatResponse.ok) {
              throw new Error(
                chatData.detail || 'AI response generation failed.',
              )
            }

            setAiResponse(chatData.response)
          } finally {
            setIsThinking(false)
          }
        } catch (err) {
          setError(
            err instanceof Error
              ? err.message
              : 'Something went wrong during processing.',
          )
        } finally {
          setIsTranscribing(false)
          chunksRef.current = []
        }
      }

      recorder.onerror = () => {
        stream.getTracks().forEach((track) => track.stop())
        setIsListening(false)
        setError('Audio recording failed. Please try again.')
      }

      recorderRef.current = recorder
      recorder.start()

      setIsListening(true)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to access the microphone.',
      )
    }
  }

  return (
    <div className="app-container">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">V</div>
          <span>VoxAgent</span>
        </div>

        <div className="connection-status">
          <span className="status-dot"></span>
          System Ready
        </div>
      </header>

      <main className="main-content">
        <div className="welcome-section">
          <span className="eyebrow">YOUR AI VOICE ASSISTANT</span>

          <h1>
            Your voice.
            <br />
            <span>Your intelligent assistant.</span>
          </h1>

          <p>
            Ask questions, explore ideas, and get things done.
            <br />
            Just speak naturally.
          </p>
        </div>

        <section className="voice-section">
          <div className={`voice-orb ${isListening ? 'active' : ''}`}>
            <div className="orb-inner">
              <span className="orb-symbol">✦</span>
            </div>
          </div>

          <p className="voice-status">
            {isListening
              ? 'Listening to you...'
              : isThinking
                ? 'Thinking...'
                : isTranscribing
                  ? 'Transcribing audio...'
                  : 'Ready when you are'}
          </p>

          <p className="voice-description">
            {isListening
              ? 'Speak clearly. Click stop when finished.'
              : isThinking
                ? 'Nemotron is generating your response.'
                : isTranscribing
                  ? 'Whisper is processing your recording.'
                  : 'Press the microphone to start a conversation.'}
          </p>

          <button
            className={`mic-button ${isListening ? 'recording' : ''}`}
            onClick={handleMicrophone}
            disabled={isTranscribing}
            aria-label={isListening ? 'Stop listening' : 'Start listening'}
          >
            {isListening ? '■' : '🎙'}
          </button>

          <span className="mic-label">
            {isListening
              ? 'STOP RECORDING'
              : isTranscribing
                ? 'PROCESSING'
                : 'START SPEAKING'}
          </span>
        </section>

        <section className="conversation-section">
          <div className="conversation-header">
            <h2>Conversation</h2>
            <span>NEW SESSION</span>
          </div>

          <div className="empty-conversation" aria-live="polite">
            {error ? (
              <p role="alert">{error}</p>
            ) : transcription ? (
              <>
                <span className="empty-icon">✦</span>

                <p>{transcription}</p>
                <span>Your message</span>

                {isThinking ? (
                  <p>Generating AI response...</p>
                ) : aiResponse ? (
                  <>
                    <span className="empty-icon">✧</span>
                    <p>{aiResponse}</p>
                    <span>VoxAgent's response</span>
                  </>
                ) : null}
              </>
            ) : (
              <>
                <span className="empty-icon">✧</span>
                <p>Your conversation will appear here.</p>
                <span>Start speaking to interact with VoxAgent.</span>
              </>
            )}
          </div>
        </section>

        <footer className="footer">
          Powered by Whisper & NVIDIA Nemotron
        </footer>
      </main>
    </div>
  )
}

export default App