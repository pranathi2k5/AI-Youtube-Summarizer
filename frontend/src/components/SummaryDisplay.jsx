import React from 'react';

const SummaryDisplay = ({ summaries, videoUrl }) => {
    if (!summaries || summaries.length === 0) {
        return null;
    }

    // Create a clickable YouTube link with the start time
    const getClickableLink = (startTimeSec) => {
        try {
            // Basic approach: Add &t=XXs to URL 
            // Need to handle both ?v= and youtu.be/ links
            const url = new URL(videoUrl);
            if (url.hostname.includes('youtube.com')) {
                url.searchParams.set('t', Math.floor(startTimeSec) + 's');
            } else if (url.hostname.includes('youtu.be')) {
                url.search = `?t=${Math.floor(startTimeSec)}s`;
            }
            return url.toString();
        } catch (e) {
            // Fallback if URL is totally invalid somehow
            return videoUrl;
        }
    };

    return (
        <div className="results-container">
            <h2>Video Summary</h2>

            <div className="summary-list">
                {summaries.map((block, idx) => (
                    <div key={idx} className="summary-block">
                        <div className="summary-header">
                            <a
                                href={getClickableLink(block.start_time_seconds)}
                                target="_blank"
                                rel="noreferrer noopener"
                                className="timestamp-badge"
                                title="Click to open video exactly at this timestamp"
                            >
                                {block.timestamp_label}
                            </a>
                            <h3>{block.heading}</h3>
                        </div>

                        <ul>
                            {block.points.map((pt, i) => (
                                <li key={i}>{pt}</li>
                            ))}
                        </ul>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default SummaryDisplay;
