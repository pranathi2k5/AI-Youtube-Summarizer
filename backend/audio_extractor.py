import yt_dlp
import os
import uuid

def download_audio(youtube_url: str, output_dir: str = "/tmp") -> str:
    """
    Downloads the best audio from a YouTube video and converts it to WAV format.
    Returns the file path to the WAV file.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # Generate a unique ID for the filename to prevent collisions
    file_id = str(uuid.uuid4())
    output_template = os.path.join(output_dir, f"{file_id}.%(ext)s")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
        'outtmpl': output_template,
        'quiet': True,
        'no_warnings': True
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([youtube_url])
        
    # The postprocessor changes the extension to .wav
    wav_path = os.path.join(output_dir, f"{file_id}.wav")
    
    if os.path.exists(wav_path):
        return wav_path
    else:
        raise Exception(f"Failed to extract audio to {wav_path}")
