from pathlib import Path
from tulisin.exceptions import StorageError
from tulisin.models import OutputFormat


def save_transcript(
    content: str,
    output_dir: Path,
    video_id: str,
    output_format: OutputFormat,
) -> Path:
    """Simpan teks transkrip ke file di folder tujuan."""
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{video_id}.{output_format.value}"
        file_path = output_dir / filename
        file_path.write_text(content, encoding="utf-8")
        return file_path.resolve()
    except OSError as exc:
        raise StorageError(f"Gagal menyimpan file ke {output_dir}: {exc}") from exc