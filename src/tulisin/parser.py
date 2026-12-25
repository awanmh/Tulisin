import re
from tulisin.exceptions import InvalidURLError

_YOUTUBE_PATTERNS = [
    r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
    r"(?:youtu\.be\/)([0-9A-Za-z_-]{11})",
    r"(?:youtube\.com\/shorts\/)([0-9A-Za-z_-]{11})",
    r"(?:youtube\.com\/embed\/)([0-9A-Za-z_-]{11})",
]


def extract_video_id(url: str) -> str:
    """Ekstrak 11 karakter video_id dari berbagai format URL YouTube."""
    cleaned = url.strip()
    if not cleaned:
        raise InvalidURLError("Link YouTube belum diisi.")

    # Jika user langsung menempelkan video_id (11 karakter)
    if re.fullmatch(r"[0-9A-Za-z_-]{11}", cleaned):
        return cleaned

    for pattern in _YOUTUBE_PATTERNS:
        match = re.search(pattern, cleaned)
        if match:
            return match.group(1)

    raise InvalidURLError(f"Format link YouTube tidak dikenali: {cleaned}")