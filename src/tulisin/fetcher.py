from typing import List
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)

from tulisin.exceptions import TranscriptFetchError
from tulisin.models import TranscriptResult, TranscriptSnippet


def fetch_transcript(video_id: str, languages: List[str]) -> TranscriptResult:
    """Ambil transkrip dari YouTube berdasarkan prioritas bahasa."""
    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id, languages=languages)

        snippets = [
            TranscriptSnippet(
                text=item.text.replace("\n", " ").strip(),
                start=float(item.start),
                duration=float(item.duration),
            )
            for item in fetched
        ]

        return TranscriptResult(
            video_id=video_id,
            language=getattr(fetched, "language_code", languages[0]),
            snippets=snippets,
        )
    except TranscriptsDisabled as exc:
        raise TranscriptFetchError("Subtitle/transkrip dinonaktifkan pada video ini.") from exc
    except NoTranscriptFound as exc:
        langs = ", ".join(languages)
        raise TranscriptFetchError(
            f"Tidak ditemukan transkrip untuk bahasa: [{langs}]."
        ) from exc
    except VideoUnavailable as exc:
        raise TranscriptFetchError("Video tidak tersedia atau bersifat privat.") from exc
    except Exception as exc:
        raise TranscriptFetchError(f"Terjadi kesalahan saat mengambil transkrip: {exc}") from exc