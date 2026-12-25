from pathlib import Path

from tulisin.exceptions import TulisinError
from tulisin.fetcher import fetch_transcript
from tulisin.formatter import format_transcript
from tulisin.models import AppConfig, OutputFormat
from tulisin.parser import extract_video_id
from tulisin.storage import save_transcript
from tulisin.ui import (
    console,
    pause,
    show_banner,
    show_error,
    show_menu,
    show_status,
    show_success,
    show_warning,
)


def _handle_process(config: AppConfig) -> None:
    try:
        video_id = extract_video_id(config.url)
        with console.status(
            f"[bold cyan]Mengambil transkrip untuk {video_id}...[/bold cyan]",
            spinner="dots",
        ):
            result = fetch_transcript(
                video_id,
                config.languages,
                cookies_path=config.cookies_path,
            )
            formatted = format_transcript(result, config.output_format)
            saved_path = save_transcript(
                formatted,
                config.output_dir,
                result.video_id,
                config.output_format,
            )
        show_success(
            f"Transkrip ({result.language}) tersimpan di:\n[cyan]{saved_path}[/cyan]"
        )
    except TulisinError as exc:
        show_error(str(exc))


def run() -> None:
    config = AppConfig()

    while True:
        show_banner()
        show_status(config)
        show_menu()

        choice = console.input("\n[bold]Pilih menu (0-6): [/bold]").strip()

        if choice == "1":
            url = console.input("[cyan]Tempel link YouTube: [/cyan]").strip()
            if url:
                config.url = url
            else:
                show_warning("Link tidak diubah.")
                pause()

        elif choice == "2":
            folder = console.input(
                f"[cyan]Masukkan folder tujuan (Enter untuk {config.output_dir}): [/cyan]"
            ).strip()
            if folder:
                config.output_dir = Path(folder)

        elif choice == "3":
            langs = console.input(
                "[cyan]Masukkan kode bahasa dipisah koma (contoh: id,en): [/cyan]"
            ).strip()
            parsed = [item.strip().lower() for item in langs.split(",") if item.strip()]
            if parsed:
                config.languages = parsed
            else:
                show_warning("Bahasa tidak diubah.")
                pause()

        elif choice == "4":
            fmt = console.input(
                "[cyan]Pilih format (txt / srt / json): [/cyan]"
            ).strip().lower()
            try:
                config.output_format = OutputFormat(fmt)
            except ValueError:
                show_warning("Format tidak valid. Gunakan txt, srt, atau json.")
                pause()

        elif choice == "5":
            cookies_input = console.input(
                "[cyan]Path file cookies.txt (ketik 'hapus' untuk mengosongkan, Enter untuk batal): [/cyan]"
            ).strip()
            if cookies_input.lower() == "hapus":
                config.cookies_path = None
            elif cookies_input:
                candidate = Path(cookies_input)
                if candidate.is_file():
                    config.cookies_path = candidate
                else:
                    show_warning(f"File cookies tidak ditemukan: {candidate}")
                    pause()
            else:
                show_warning("File cookies tidak diubah.")
                pause()

        elif choice == "6":
            _handle_process(config)
            pause()

        elif choice == "0":
            console.print("\n[dim]Sampai jumpa![/dim]")
            break

        else:
            show_warning("Pilihan tidak valid, silakan masukkan angka 0 sampai 6.")
            pause()