import React, { useState } from 'react';
import VideoForm from './components/VideoForm';
import SummaryDisplay from './components/SummaryDisplay';
import ChatBox from './components/ChatBox';
import { summarizeVideo } from './services/api';
import './styles.css';

function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [summaryData, setSummaryData] = useState(null);

  const handleGenerateSummary = async (url, language, length) => {
    setLoading(true);
    setError(null);
    setSummaryData(null);

    try {
      const data = await summarizeVideo(url, language, length);
      setSummaryData(data);
    } catch (err) {
      console.error(err);
      if (err.response) {
        const status = err.response.status;
        const detail = err.response.data?.detail;
        if (status === 429) {
          setError(`⚠️ Rate Limit: ${detail || 'Gemini free-tier quota exceeded. Please wait ~2 minutes and try again, or use a shorter video.'}`);
        } else if (detail) {
          setError(`Error: ${detail}`);
        } else {
          setError('An unexpected server error occurred. Please try again.');
        }
      } else if (err.request) {
        setError('Cannot reach the backend server. Make sure it is running on http://localhost:8000');
      } else {
        setError('An unexpected error occurred. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header>
        <h1>Video Summarizer</h1>
        <p>Extract intelligent summaries from YouTube in English, Hindi, or Telugu</p>
      </header>

      <main>
        <VideoForm onSubmit={handleGenerateSummary} isLoading={loading} />

        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Downloading audio and generating summary... This might take a few minutes for longer videos.</p>
          </div>
        )}

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {summaryData && (
          <>
            <SummaryDisplay summaries={summaryData.summaries} videoUrl={summaryData.video_url} />
            <ChatBox videoUrl={summaryData.video_url} />
          </>
        )}
      </main>
    </div>
  );
}

export default App;
