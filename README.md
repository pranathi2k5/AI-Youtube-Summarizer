# Multilingual Timestamp-Aware YouTube Video Summarizer

A full-stack web application that downloads a YouTube video's audio, transcribes it locally using OpenAI Whisper, and summarizes it using a **free local LLM via Ollama** — no API keys or internet required for AI features.

Supports: **English**, **Hindi (Devanagari)**, and **Telugu script** output.  
Features: **Clickable timestamps** that open the video at the exact summarized moment.

---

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

## How It Works (Viva Notes)

1. **Audio Extraction** → `yt-dlp` downloads best audio, `ffmpeg` converts to `.wav`
2. **Transcription** → Whisper `base` model runs locally, outputs segments with timestamps
3. **Chunking** → `processor.py` merges tiny segments into 2-minute logical blocks
4. **Summarization** → `mistral` model (via Ollama) generates heading + bullet points in chosen language
5. **Frontend** → React displays results with clickable timestamp badges

---

## Changing the Ollama Model

In `backend/summarizer.py` and `backend/translator.py`, change the `OLLAMA_MODEL` variable:
```python
OLLAMA_MODEL = "llama3"   # or "gemma2", "phi3", etc.
```
Then pull that model: `ollama pull llama3`
