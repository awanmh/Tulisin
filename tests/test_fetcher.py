from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from youtube_transcript_api._errors import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeRequestFailed,
)

from tulisin.exceptions import TranscriptFetchError
from tulisin.fetcher import fetch_transcript
from tulisin.models import TranscriptResult, TranscriptSnippet
from tulisin.ytdlp_fallback import _parse_vtt


def _make_fetched(snippets, language_code="id"):
    class _Fetched(list):
        pass

    obj = _Fetched(snippets)
    obj.language_code = language_code
    return obj


def test_ip_blocked_without_fallback_raises_clean_message() -> None:
    mock_api = MagicMock()
    mock_api.fetch.side_effect = IpBlocked("abc12345678")

    with patch("tulisin.fetcher.YouTubeTranscriptApi", return_value=mock_api):
        with pytest.raises(TranscriptFetchError) as exc_info:
            fetch_transcript("abc12345678", ["id"], use_ytdlp_fallback=False)

    msg = str(exc_info.value)
    assert "VPN/WARP" in msg
    assert "cookies.txt" in msg
    assert "jdepoix/youtube-transcript-api" not in msg


def test_request_blocked_triggers_ytdlp_fallback_with_cookies(tmp_path: Path) -> None:
    cookies = tmp_path / "cookies.txt"
    cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")

    mock_api = MagicMock()
    mock_api.fetch.side_effect = RequestBlocked("abc12345678")

    fallback_result = TranscriptResult(
        video_id="abc12345678",
        language="id",
        snippets=[TranscriptSnippet(text="Halo dari yt-dlp", start=0.0, duration=2.0)],
    )

    with (
        patch("tulisin.fetcher.YouTubeTranscriptApi", return_value=mock_api),
        patch("tulisin.fetcher.fetch_with_ytdlp", return_value=fallback_result) as mock_fb,
    ):
        result = fetch_transcript(
            "abc12345678",
            ["id", "en"],
            cookies_path=cookies,
            use_ytdlp_fallback=True,
        )

    assert result == fallback_result
    mock_fb.assert_called_once_with("abc12345678", ["id", "en"], cookies_path=cookies)


def test_retry_on_transient_error_then_success() -> None:
    mock_api = MagicMock()
    mock_api.fetch.side_effect = [
        YouTubeRequestFailed("abc12345678", "503"),
        YouTubeRequestFailed("abc12345678", "503"),
        _make_fetched([SimpleNamespace(text="Berhasil", start=0.0, duration=1.5)]),
    ]

    with (
        patch("tulisin.fetcher.YouTubeTranscriptApi", return_value=mock_api),
        patch("tulisin.fetcher.time.sleep") as mock_sleep,
    ):
        result = fetch_transcript("abc12345678", ["id"], max_retries=2, base_delay=2.0)

    assert result.snippets[0].text == "Berhasil"
    assert mock_api.fetch.call_count == 3
    assert [c.args[0] for c in mock_sleep.call_args_list] == [2.0, 4.0]


@pytest.mark.parametrize(
    "exc",
    [
        TranscriptsDisabled("abc12345678"),
        VideoUnavailable("abc12345678"),
        NoTranscriptFound("abc12345678", ["id"], {}),
    ],
)
def test_permanent_errors_do_not_retry(exc: Exception) -> None:
    mock_api = MagicMock()
    mock_api.fetch.side_effect = exc

    with (
        patch("tulisin.fetcher.YouTubeTranscriptApi", return_value=mock_api),
        patch("tulisin.fetcher.time.sleep") as mock_sleep,
    ):
        with pytest.raises(TranscriptFetchError):
            fetch_transcript("abc12345678", ["id"], max_retries=2)

    assert mock_api.fetch.call_count == 1
    mock_sleep.assert_not_called()


def test_parse_vtt_strips_tags_and_deduplicates() -> None:
    vtt = """WEBVTT

00:00:00.000 --> 00:00:02.000
<c>Halo</c> dunia

00:00:02.000 --> 00:00:03.500
Halo dunia

00:00:03.500 --> 00:00:05.000
Baris kedua
"""
    snippets = _parse_vtt(vtt)
    assert len(snippets) == 2
    assert snippets[0] == TranscriptSnippet(text="Halo dunia", start=0.0, duration=2.0)
    assert snippets[1] == TranscriptSnippet(text="Baris kedua", start=3.5, duration=1.5)
