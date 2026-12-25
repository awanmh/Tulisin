import json
from tulisin.models import OutputFormat, TranscriptResult


def _format_timestamp_srt(seconds: float) -> str:
    """Ubah detik menjadi format timestamp SRT (HH:MM:SS,mmm)."""
    total_millis = int(round(max(0.0, seconds) * 1000))
    total_seconds, millis = divmod(total_millis, 1000)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_transcript(result: TranscriptResult, output_format: OutputFormat) -> str:
    """Ubah TranscriptResult menjadi string sesuai format yang dipilih."""
    if output_format == OutputFormat.TXT:
        return "\n".join(s.text for s in result.snippets if s.text)

    if output_format == OutputFormat.SRT:
        blocks = []
        for idx, s in enumerate(result.snippets, start=1):
            start_ts = _format_timestamp_srt(s.start)
            end_ts = _format_timestamp_srt(s.start + s.duration)
            blocks.append(f"{idx}\n{start_ts} --> {end_ts}\n{s.text}")
        return "\n\n".join(blocks)

    if output_format == OutputFormat.JSON:
        payload = {
            "video_id": result.video_id,
            "language": result.language,
            "snippets": [
                {"text": s.text, "start": s.start, "duration": s.duration}
                for s in result.snippets
            ],
        }
        return json.dumps(payload, indent=2, ensure_ascii=False)

    raise ValueError(f"Format output tidak didukung: {output_format}")