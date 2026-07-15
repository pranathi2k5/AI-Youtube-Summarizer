from typing import List, Dict, Any

def process_segments(segments: List[Dict[str, Any]], block_duration_sec: int = 120) -> List[Dict[str, Any]]:
    """
    Groups whisper segments into logical blocks of `block_duration_sec` seconds.
    Returns a list of grouped chunks, e.g.:
    [
        {
            "start": 0.0,
            "end": 120.5,
            "text": "..."
        },
        ...
    ]
    """
    if not segments:
        return []

    chunks = []
    
    current_chunk_text = []
    current_start = segments[0]["start"]
    current_end = segments[0]["end"]
    
    for seg in segments:
        # If adding this segment exceeds the block_duration_sec relative to current_start 
        # (and we already have some text), finalize the chunk.
        if (seg["end"] - current_start) > block_duration_sec and current_chunk_text:
            chunks.append({
                "start": current_start,
                "end": current_end,
                "text": " ".join(current_chunk_text)
            })
            
            # Start new chunk
            current_chunk_text = [seg["text"]]
            current_start = seg["start"]
            current_end = seg["end"]
        else:
            # Add to current chunk
            current_chunk_text.append(seg["text"])
            current_end = seg["end"]
            
    # Add final chunk
    if current_chunk_text:
        chunks.append({
            "start": current_start,
            "end": current_end,
            "text": " ".join(current_chunk_text)
        })
        
    return chunks
