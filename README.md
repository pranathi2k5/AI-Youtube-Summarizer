# Multilingual Timestamp-Aware YouTube Video Summarizer

An AI-powered full-stack web application that automatically downloads a YouTube video's audio, transcribes it locally using OpenAI Whisper, and generates concise multilingual summaries using a locally hosted LLM through Ollama.

The application supports **English, Hindi (Devanagari), and Telugu** output and provides **clickable timestamps** that take users directly to the corresponding moment in the YouTube video.

## ✨ Features

- 🎥 YouTube video processing using `yt-dlp`
- 🎙️ Local speech-to-text transcription using **OpenAI Whisper**
- 🤖 Local LLM-based summarization using **Mistral via Ollama**
- 🌐 Multilingual output:
  - English
  - Hindi (Devanagari)
  - Telugu
- ⏱️ Timestamp-aware summaries
- 🔗 Clickable timestamps that open the video at the corresponding moment
- 🧩 Intelligent transcript chunking for long videos
- 🔒 Local AI inference without requiring external LLM APIs or API keys
- 📚 FastAPI backend with interactive Swagger documentation
- ⚛️ React frontend

## 🏗️ System Architecture

```text
                 YouTube Video URL
                        │
                        ▼
                   yt-dlp
                        │
                        ▼
                 Audio Extraction
                        │
                      FFmpeg
                        │
                        ▼
                WAV Audio File
                        │
                        ▼
                 OpenAI Whisper
                        │
                        ▼
             Timestamped Transcript
                        │
                        ▼
               Transcript Chunking
                        │
                        ▼
              2-Minute Logical Blocks
                        │
                        ▼
              Mistral via Ollama
                        │
                        ▼
             Structured Summaries
              + Headings + Timestamps
                        │
                        ▼
                  React Frontend
                        │
                        ▼
             Interactive Summary

---
## 🛠️ Tech Stack

- **Frontend:** React, JavaScript
- **Backend:** Python, FastAPI
- **Speech-to-Text:** OpenAI Whisper
- **LLM:** Mistral via Ollama
- **Media Processing:** yt-dlp, FFmpeg

## Prerequisites (install once)

- **Python 3.10+**
- **Node.js 18+**
- **ffmpeg** — required for audio extraction
  - Mac: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)
- **Ollama** — free local LLM runner
  1. Download from [ollama.com](https://ollama.com)
  2. After installing, pull the model: `ollama pull mistral`

---

## Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

In a separate terminal, make sure Ollama is running:
```bash
ollama serve
```

Then start the FastAPI server:
```bash
uvicorn main:app --reload
```

> Backend runs at: `http://localhost:8000`  
> Swagger docs: `http://localhost:8000/docs`

---

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

> Frontend runs at: `http://localhost:5173`

---
## 📸 Screenshots

### Video Input
![Video Input](screenshots/input.png)

### Generated Summary
![Summary](screenshots/summary.png)

### Timestamp Navigation
![Timestamp](screenshots/timestamp.png)


