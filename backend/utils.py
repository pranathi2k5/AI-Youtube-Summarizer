def format_timestamp(seconds: float) -> str:
    """
    Converts seconds (float) to HH:MM:SS format
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

def create_timestamp_label(start: float, end: float) -> str:
    """
    Creates a label like "00:02:10 - 00:04:20"
    """
    return f"{format_timestamp(start)} - {format_timestamp(end)}"
