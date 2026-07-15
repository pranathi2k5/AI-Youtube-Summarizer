import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const summarizeVideo = async (url, language, length) => {
  const response = await apiClient.post('/summarize', {
    youtube_url: url,
    language,
    length,
  });
  return response.data;
};

export const askQuestion = async (url, question) => {
  const response = await apiClient.post('/chat', {
    video_url: url,
    question: question,
  });
  return response.data;
};
