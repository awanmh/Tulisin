import time
from pathlib import Path
from typing import List, Optional

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeRequestFailed,
)

from tulisin.exceptions import TranscriptFetchError
from tulisin.models import TranscriptResult, TranscriptSnippet
from tulisin.ytdlp_fallback import fetch_with_ytdlp

_RATE_LIMIT_MESSAGE = (
    "YouTube membatasi atau memblokir sementara request dari IP ini. "
    "Coba matikan VPN/WARP, pindah ke hotspot HP, gunakan file cookies.txt, "
    "atau tunggu beberapa saat sebelum mencoba lagi."
)


def fetch_transcript(
    video_id: str,
    languages: List[str],
    cookies_path: Optional[Path] = None,
    max_retries: int = 2,
    base_delay: float = 2.0,
    request_delay: float = 0.0,
    use_ytdlp_fallback: bool = True,
) -> TranscriptResult:
    """Ambil transkrip dari YouTube dengan retry ringan dan fallback yt-dlp."""
    if request_delay > 0:
        time.sleep(request_delay)

    api = YouTubeTranscriptApi()
    last_transient_error: Optional[Exception] = None

    for attempt in range(max_retries + 1):
        try:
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
        except (RequestBlocked, IpBlocked) as exc:
            if use_ytdlp_fallback:
                return fetch_with_ytdlp(
                    video_id,
                    languages,
                    cookies_path=cookies_path,
                )
            raise TranscriptFetchError(_RATE_LIMIT_MESSAGE) from exc
        except TranscriptsDisabled as exc:
            raise TranscriptFetchError(
                "Subtitle/transkrip dinonaktifkan pada video ini."
            ) from exc
        except NoTranscriptFound as exc:
            langs = ", ".join(languages)
            raise TranscriptFetchError(
                f"Tidak ditemukan transkrip untuk bahasa: [{langs}]."
            ) from exc
        except VideoUnavailable as exc:
            raise TranscriptFetchError(
                "Video tidak tersedia atau bersifat privat."
            ) from exc
        except (YouTubeRequestFailed, ConnectionError, TimeoutError) as exc:
            last_transient_error = exc
            if attempt < max_retries:
                time.sleep(base_delay * (2**attempt))
                continue
            break
        except Exception as exc:
            raise TranscriptFetchError(
                f"Terjadi kesalahan saat mengambil transkrip: {exc}"
            ) from exc

    raise TranscriptFetchError(
        f"Gagal menghubungi YouTube setelah {max_retries + 1} percobaan: "
        f"{last_transient_error}"
    ) from last_transient_error
