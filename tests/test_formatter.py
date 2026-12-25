import json
import pytest

from tulisin.formatter import _format_timestamp_srt, format_transcript
from tulisin.models import OutputFormat, TranscriptResult, TranscriptSnippet


@pytest.fixture
def sample_result() -> TranscriptResult:
    return TranscriptResult(
        video_id="byotrp2mM_s",
        language="id",
        snippets=[
            TranscriptSnippet(text="Halo semuanya", start=0.0, duration=2.5),
            TranscriptSnippet(text="Selamat datang", start=2.5, duration=3.25),
        ],
    )


def test_format_timestamp_srt_standard() -> None:
    assert _format_timestamp_srt(0.0) == "00:00:00,000"
    assert _format_timestamp_srt(65.5) == "00:01:05,500"
    assert _format_timestamp_srt(3661.123) == "01:01:01,123"


def test_format_timestamp_srt_rounding_carry() -> None:
    assert _format_timestamp_srt(1.9999) == "00:00:02,000"


def test_format_transcript_txt(sample_result: TranscriptResult) -> None:
    output = format_transcript(sample_result, OutputFormat.TXT)
    assert output == "Halo semuanya\nSelamat datang"


def test_format_transcript_srt(sample_result: TranscriptResult) -> None:
    output = format_transcript(sample_result, OutputFormat.SRT)
    assert "1\n00:00:00,000 --> 00:00:02,500\nHalo semuanya" in output
    assert "2\n00:00:02,500 --> 00:00:05,750\nSelamat datang" in output


def test_format_transcript_json(sample_result: TranscriptResult) -> None:
    output = format_transcript(sample_result, OutputFormat.JSON)
    parsed = json.loads(output)
    assert parsed["video_id"] == "byotrp2mM_s"
    assert parsed["language"] == "id"
    assert len(parsed["snippets"]) == 2
    assert parsed["snippets"][0]["text"] == "Halo semuanya"
