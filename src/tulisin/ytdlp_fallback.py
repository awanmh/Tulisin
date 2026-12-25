import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional

from tulisin.exceptions import TranscriptFetchError
from tulisin.models import TranscriptResult, TranscriptSnippet

_VTT_TIMESTAMP_RE = re.compile(
    r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2}[.,]\d{3})"
)
_VTT_TAG_RE = re.compile(r"<[^>]+>")


def _vtt_time_to_seconds(ts: str) -> float:
    """Konversi timestamp VTT (HH:MM:SS.mmm atau HH:MM:SS,mmm) ke detik."""
    normalized = ts.replace(",", ".")
    hours, minutes, seconds = normalized.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def _parse_vtt(content: str) -> List[TranscriptSnippet]:
    """Parse isi file WebVTT menjadi daftar TranscriptSnippet."""
    snippets: List[TranscriptSnippet] = []
    blocks = re.split(r"\r?\n\r?\n+", content.strip())
    last_text = ""

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        ts_idx = next(
            (i for i, line in enumerate(lines) if _VTT_TIMESTAMP_RE.search(line)),
            None,
        )
        if ts_idx is None:
            continue

        match = _VTT_TIMESTAMP_RE.search(lines[ts_idx])
        if not match:
            continue

        start = _vtt_time_to_seconds(match.group(1))
        end = _vtt_time_to_seconds(match.group(2))
        raw_text = " ".join(lines[ts_idx + 1 :])
        clean_text = _VTT_TAG_RE.sub("", raw_text).replace("&nbsp;", " ").strip()

        if not clean_text or clean_text == last_text:
            continue

        last_text = clean_text
        snippets.append(
            TranscriptSnippet(
                text=clean_text,
                start=start,
                duration=max(0.0, round(end - start, 3)),
            )
        )

    return snippets


def _resolve_ytdlp_cmd() -> Optional[List[str]]:
    """Cari executable yt-dlp di PATH atau modul Python yt_dlp."""
    binary = shutil.which("yt-dlp")
    if binary:
        return [binary]
    if importlib.util.find_spec("yt_dlp") is not None:
        return [sys.executable, "-m", "yt_dlp"]
    return None


def _select_subtitle_file(temp_dir: Path, video_id: str, languages: List[str]) -> Optional[Path]:
    """Pilih file subtitle .vtt terbaik sesuai urutan prioritas bahasa."""
    vtt_files = sorted(temp_dir.glob(f"{video_id}*.vtt"))
    if not vtt_files:
        return None

    for lang in languages:
        for vtt_file in vtt_files:
            if f".{lang}." in vtt_file.name:
                return vtt_file

    return vtt_files[0]


def _extract_language_from_filename(path: Path, fallback: str) -> str:
    """Ambil kode bahasa dari nama file seperti video_id.id.vtt."""
    parts = path.stem.split(".")
    if len(parts) >= 2:
        return parts[-1]
    return fallback


def fetch_with_ytdlp(
    video_id: str,
    languages: List[str],
    cookies_path: Optional[Path] = None,
) -> TranscriptResult:
    """Fallback pengambilan transkrip menggunakan yt-dlp."""
    base_cmd = _resolve_ytdlp_cmd()
    if base_cmd is None:
        raise TranscriptFetchError(
            "YouTube memblokir IP ini dan fallback `yt-dlp` belum ter-install. "
            "Install dengan `pip install yt-dlp`, atau matikan VPN/WARP lalu coba lagi."
        )

    url = f"https://www.youtube.com/watch?v={video_id}"
    lang_arg = ",".join(languages)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        output_template = str(tmp_path / "%(id)s.%(ext)s")
        cmd = [
            *base_cmd,
            "--skip-download",
            "--write-sub",
            "--write-auto-sub",
            "--sub-format",
            "vtt",
            "--sub-langs",
            lang_arg,
            "--no-warnings",
            "--quiet",
            "-o",
            output_template,
        ]
        if cookies_path is not None and cookies_path.is_file():
            cmd.extend(["--cookies", str(cookies_path)])
        cmd.append(url)

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
        except OSError as exc:
            raise TranscriptFetchError(
                f"Gagal menjalankan fallback yt-dlp: {exc}"
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise TranscriptFetchError(
                "Fallback yt-dlp melewati batas waktu (timeout 60 detik)."
            ) from exc

        sub_file = _select_subtitle_file(tmp_path, video_id, languages)
        if sub_file is None:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            short_detail = f" ({detail[-1]})" if detail else ""
            raise TranscriptFetchError(
                "YouTube memblokir IP ini dan fallback yt-dlp tidak menemukan subtitle"
                f"{short_detail}. Coba matikan VPN/WARP, pindah ke hotspot HP, "
                "atau gunakan file cookies.txt."
            )

        content = sub_file.read_text(encoding="utf-8", errors="replace")
        snippets = _parse_vtt(content)
        if not snippets:
            raise TranscriptFetchError(
                "Fallback yt-dlp mengunduh file subtitle kosong."
            )

        lang_code = _extract_language_from_filename(sub_file, languages[0])
        return TranscriptResult(
            video_id=video_id,
            language=lang_code,
            snippets=snippets,
        )
