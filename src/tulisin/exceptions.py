class TulisinError(Exception):
    """Base exception untuk semua error di Tulisin."""


class InvalidURLError(TulisinError):
    """Link YouTube tidak valid atau video ID tidak ditemukan."""


class TranscriptFetchError(TulisinError):
    """Gagal mengambil transkrip dari YouTube."""


class StorageError(TulisinError):
    """Gagal menyimpan file hasil transkrip."""