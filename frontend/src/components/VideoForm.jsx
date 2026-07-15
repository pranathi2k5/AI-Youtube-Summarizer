import React, { useState } from 'react';

const VideoForm = ({ onSubmit, isLoading }) => {
    const [url, setUrl] = useState('');
    const [language, setLanguage] = useState('english');
    const [length, setLength] = useState('medium');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (url.trim() && !isLoading) {
            onSubmit(url, language, length);
        }
    };

    return (
        <form onSubmit={handleSubmit}>
            <div className="form-group">
                <label htmlFor="url">YouTube Video URL</label>
                <input
                    type="text"
                    id="url"
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    placeholder="https://www.youtube.com/watch?v=..."
                    disabled={isLoading}
                    required
                />
            </div>

            <div className="controls-row">
                <div className="form-group">
                    <label htmlFor="language">Summary Language</label>
                    <select
                        id="language"
                        value={language}
                        onChange={(e) => setLanguage(e.target.value)}
                        disabled={isLoading}
                    >
                        <option value="english">English</option>
                        <option value="hindi">Hindi (हिंदी)</option>
                        <option value="telugu">Telugu (తెలుగు)</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="length">Detail Level</label>
                    <select
                        id="length"
                        value={length}
                        onChange={(e) => setLength(e.target.value)}
                        disabled={isLoading}
                    >
                        <option value="short">Short (1-2 points/min)</option>
                        <option value="medium">Medium (3-4 points/min)</option>
                    </select>
                </div>
            </div>

            <button type="submit" disabled={isLoading || !url.trim()}>
                {isLoading ? 'Processing Video...' : 'Generate Summary'}
            </button>
        </form>
    );
};

export default VideoForm;
