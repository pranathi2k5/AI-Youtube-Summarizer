import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

from audio_extractor import download_audio
from transcriber import transcribe_audio
from processor import process_segments
from summarizer import generate_summary_for_chunk, generate_overall_summary
from utils import create_timestamp_label

app = FastAPI(title="YouTube Video Summarizer API")

# Simple in-memory cache to store full transcripts for the QA Chatbot
transcript_cache = {}

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SummarizeRequest(BaseModel):
    youtube_url: str
    language: str # 'english', 'hindi', 'telugu'
    length: str # 'short', 'medium'

class SummaryBlock(BaseModel):
    timestamp_label: str
    start_time_seconds: float
    heading: str
    points: List[str]

class SummarizeResponse(BaseModel):
    summaries: List[SummaryBlock]
    video_url: str

@app.post("/summarize", response_model=SummarizeResponse)
async def summarize_video(request: SummarizeRequest):
    if not request.youtube_url:
        raise HTTPException(status_code=400, detail="YouTube URL is required")
        
    try:
        # Step 1: Extract Audio
        print(f"Downloading audio from {request.youtube_url}...")
        wav_path = download_audio(request.youtube_url)
        
        # Step 2: Transcribe
        print("Transcribing audio...")
        raw_segments = transcribe_audio(wav_path)
        
        # Optional: cleanup WAV file immediately after parsing to save space
        if os.path.exists(wav_path):
            os.remove(wav_path)
            
        if not raw_segments:
            raise HTTPException(status_code=500, detail="Transcription produced no text.")
            
        # Save transcript to cache for the chatbot
        full_transcript = " ".join(seg["text"] for seg in raw_segments)
        transcript_cache[request.youtube_url] = full_transcript
            
        # Step 3: Process into logical blocks (2 min) — Wikipedia enrichment makes even short chunks detailed
        print("Chunking transcript...")
        chunks = process_segments(raw_segments, block_duration_sec=120)
        
        # Step 4: Summarize each block with GPT
        print("Summarizing blocks...")
        summary_blocks = []
        all_points = []
        for i, chunk in enumerate(chunks):
            try:
                gpt_res = generate_summary_for_chunk(chunk["text"], request.language, request.length)
            except RuntimeError as re:
                err_msg = str(re)
                raise HTTPException(status_code=500, detail=err_msg)
            
            summary_blocks.append(SummaryBlock(
                timestamp_label=create_timestamp_label(chunk["start"], chunk["end"]),
                start_time_seconds=chunk["start"],
                heading=gpt_res["heading"],
                points=gpt_res["points"]
            ))
            all_points.extend(gpt_res["points"])
            
        print("Reducing chunks into executive summary...")
        try:
            overall_res = generate_overall_summary(all_points, request.language, request.length)
            summary_blocks.insert(0, SummaryBlock(
                timestamp_label="0:00 - End (Overall)",
                start_time_seconds=0.0,
                heading=overall_res["heading"],
                points=overall_res["points"]
            ))
        except Exception as e:
            print(f"Non-fatal error generating executive summary: {e}")
            
        return SummarizeResponse(
            summaries=summary_blocks,
            video_url=request.youtube_url
        )
        
    except HTTPException:
        raise  # re-raise HTTP exceptions as-is
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

class ChatRequest(BaseModel):
    video_url: str
    question: str

class ChatResponse(BaseModel):
    answer: str

@app.post("/chat", response_model=ChatResponse)
async def chat_with_video(request: ChatRequest):
    context = transcript_cache.get(request.video_url)
    if not context:
        raise HTTPException(status_code=404, detail="Transcript not found. Please summarize the video first.")
    
    from chatbot import get_answer
    answer = get_answer(request.question, context)
    return ChatResponse(answer=answer)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
