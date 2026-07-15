"""
Optimised Whisper transcriber — max speed on CPU using:
  - 'tiny' model (3-4x faster than 'base', ~same accuracy for clear audio)
  - torch.inference_mode() (disables gradient tracking overhead)
  - torch inter/intra-op thread tuning for CPU parallelism
  - condition_on_previous_text=False (avoids slow repetition loops)
  - no_speech_threshold tuned to skip silent segments fast
"""

import os
import torch
import whisper
from typing import List, Dict, Any

# ── Speed settings ──────────────────────────────────────────────────────────
MODEL_SIZE = "tiny"          # tiny ≈ 4× faster than base; use 'base' or 'small' for more accuracy
NUM_THREADS = os.cpu_count() or 4

# Maximise CPU thread usage for PyTorch ops
torch.set_num_threads(NUM_THREADS)
torch.set_num_interop_threads(NUM_THREADS)

_model = None


def get_model() -> whisper.Whisper:
    global _model
    if _model is None:
        print(f"Loading Whisper '{MODEL_SIZE}' model (CPU, {NUM_THREADS} threads)...")
        _model = whisper.load_model(MODEL_SIZE, device="cpu")
        print("Model ready.")
    return _model


def transcribe_audio(audio_path: str) -> List[Dict[str, Any]]:
    """
    Transcribes audio using the tiny Whisper model with CPU-speed optimisations.
    Returns list of {start, end, text} dicts.
    """
    model = get_model()
    print(f"Transcribing {audio_path} ...")

    with torch.inference_mode():   # ~10% faster — disables autograd overhead
        result = model.transcribe(
            audio_path,
            fp16=False,                       # CPU doesn't support fp16
            condition_on_previous_text=False, # avoids slow hallucination loops
            no_speech_threshold=0.6,          # skip silent segments quickly
            compression_ratio_threshold=2.4,  # prune low-quality segments
            verbose=False
        )

    segments = []
    for seg in result.get("segments", []):
        text = seg["text"].strip()
        if text:
            segments.append({
                "start": seg["start"],
                "end":   seg["end"],
                "text":  text
            })

    return segments
