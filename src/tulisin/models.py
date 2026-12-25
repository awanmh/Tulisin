from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import List, Optional


class OutputFormat(str, Enum):
    TXT = "txt"
    SRT = "srt"
    JSON = "json"


@dataclass
class TranscriptSnippet:
    text: str
    start: float
    duration: float


@dataclass
class TranscriptResult:
    video_id: str
    language: str
    snippets: List[TranscriptSnippet]


@dataclass
class AppConfig:
    url: str = ""
    output_dir: Path = field(default_factory=lambda: Path("./output"))
    languages: List[str] = field(default_factory=lambda: ["id", "en"])
    output_format: OutputFormat = OutputFormat.TXT
    cookies_path: Optional[Path] = None