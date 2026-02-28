"""Text utility functions."""
from datetime import datetime


def now_iso() -> str:
    """
    Return current timestamp in ISO 8601 format.
    
    Returns:
        str: ISO formatted timestamp (e.g., '2026-02-27T14:30:45')
    """
    return datetime.now().isoformat(timespec='seconds')


def safe_trim(text: str, max_length: int = 1000, suffix: str = "...") -> str:
    """
    Safely trim text to a maximum length with an optional suffix.
    
    Args:
        text: Text to trim
        max_length: Maximum length before trimming
        suffix: Suffix to append if text is trimmed
    
    Returns:
        str: Trimmed text with suffix if needed
    """
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix
