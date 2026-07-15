import React, { useState } from 'react';
import { askQuestion } from '../services/api';

const ChatBox = ({ videoUrl }) => {
    const [messages, setMessages] = useState([
        { role: 'bot', text: 'Hi! Ask me anything about this video. My answers come directly from the transcript.' }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMsg = input;
        setMessages((prev) => [...prev, { role: 'user', text: userMsg }]);
        setInput('');
        setLoading(true);

        try {
            const data = await askQuestion(videoUrl, userMsg);
            setMessages((prev) => [...prev, { role: 'bot', text: data.answer }]);
        } catch (error) {
            console.error(error);
            let errorMessage = 'Sorry, I encountered an error trying to answer that.';
            if (error.response?.data?.detail) {
                errorMessage = `Error: ${error.response.data.detail}`;
            }
            setMessages((prev) => [...prev, { role: 'bot', text: errorMessage }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="chat-container">
            <h3>Video Q&A (Local API-Free Bot)</h3>
            <div className="chat-history">
                {messages.map((msg, i) => (
                    <div key={i} className={`chat-message ${msg.role}`}>
                        <span className="msg-text">{msg.text}</span>
                    </div>
                ))}
                {loading && (
                    <div className="chat-message bot">
                        <span className="typing-indicator">Searching video explicitly...</span>
                    </div>
                )}
            </div>
            <form onSubmit={handleSend} className="chat-form">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask a specific question..."
                    disabled={loading}
                />
                <button type="submit" disabled={loading || !input.trim()}>Ask</button>
            </form>
        </div>
    );
};

export default ChatBox;
