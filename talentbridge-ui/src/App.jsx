import { useState } from 'react'
import './App.css'

function App() {
  const [prompt, setPrompt] = useState('')
  const [loading, setLoading] = useState(false)
  const [videoUrl, setVideoUrl] = useState(null)
  const [error, setError] = useState('')

  const handleGenerate = async (e) => {
    e.preventDefault()
    if (!prompt) return;

    setLoading(true)
    setError('')
    setVideoUrl(null)

    try {
      const response = await fetch('http://localhost:8000/generate-video', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: prompt }),
      });

      if (!response.ok) {
        throw new Error('Our AI encountered an error while rendering your concept. Please try a different phrasing.');
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      setVideoUrl(url);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-container">
      {/* Premium Background Elements */}
      <div className="bg-mesh"></div>

      <div className="content-wrapper">
        
        <header className="hero-section">
          <div className="usp-badge">Prompt to Video Creation</div>
          <h1 className="hero-title">Visualize any concept <br/><span className="gradient-text">you wish.</span></h1>
          
          <p className="hero-subtitle">
            If it exists on YouTube, sure, refer to it. Else, let us help you create it. 
            Try it, share it with your friends, and understand mathematical concepts to their absolute depth. 
            Making studies easy to understand and deeply interesting.
          </p>
        </header>

        <main className="main-interaction">
          <form onSubmit={handleGenerate} className="prompt-form">
            <div className="input-group">
              <textarea 
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="What do you want to learn today? (e.g., 'Explain the Pythagorean theorem visually')"
                rows="3"
                disabled={loading}
              />
              <button type="submit" disabled={loading || !prompt} className={`generate-btn ${loading ? 'loading' : ''}`}>
                {loading ? (
                  <span className="btn-content">
                    <span className="spinner"></span> 
                    Agents are building...
                  </span>
                ) : 'Generate Video'}
              </button>
            </div>
          </form>

          {error && (
            <div className="error-card">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
              <p>{error}</p>
            </div>
          )}

          {loading && (
            <div className="loading-card">
              <div className="loading-steps">
                <p className="active-step">Initializing Autonomous AI Agents...</p>
                <p className="sub-step">Writing mathematical Manim code</p>
                <p className="sub-step">Compiling visual frames & fixing errors</p>
                <p className="sub-step">Synthesizing audio explanation</p>
              </div>
            </div>
          )}

          {videoUrl && !loading && (
            <div className="video-card">
              <div className="video-header">
                <h2>Your Concept, Visualized.</h2>
              </div>
              <video controls autoPlay className="result-video">
                <source src={videoUrl} type="video/mp4" />
                Your browser does not support the video tag.
              </video>
              <div className="action-footer">
                <a href={videoUrl} download="Mathematical_Concept.mp4" className="download-btn">
                  Download MP4
                </a>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}

export default App