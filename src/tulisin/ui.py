from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from tulisin import __version__
from tulisin.models import AppConfig

console = Console()


def show_banner() -> None:
    console.clear()
    title = f"[bold cyan]TULISIN[/bold cyan] [dim]v{__version__}[/dim]\n[white]YouTube Transcript Extractor[/white]"
    console.print(Panel(title, box=box.DOUBLE, border_style="cyan", padding=(1, 4)))


def show_status(config: AppConfig) -> None:
    table = Table(show_header=False, box=box.ROUNDED, border_style="dim", expand=False)
    table.add_column("Key", style="bold white", width=16)
    table.add_column("Value")

    url_display = (
        f"[green]{config.url}[/green]" if config.url else "[yellow][Belum diisi][/yellow]"
    )
    table.add_row("Link Video", url_display)
    table.add_row("Folder Simpan", f"[cyan]{config.output_dir}[/cyan]")
    table.add_row("Prioritas Bahasa", f"[magenta]{', '.join(config.languages)}[/magenta]")
    table.add_row("Format Output", f"[blue].{config.output_format.value}[/blue]")
    cookies_display = (
        f"[green]{config.cookies_path}[/green]"
        if config.cookies_path
        else "[dim][Opsional / tidak diatur][/dim]"
    )
    table.add_row("File Cookies", cookies_display)

    console.print(table)
    console.print()


def show_menu() -> None:
    menu_text = (
        "[bold cyan][1][/bold cyan] Masukkan Link Video YouTube\n"
        "[bold cyan][2][/bold cyan] Ubah Direktori Penyimpanan\n"
        "[bold cyan][3][/bold cyan] Ubah Prioritas Bahasa (contoh: id,en)\n"
        "[bold cyan][4][/bold cyan] Ubah Format Output (txt / srt / json)\n"
        "[bold cyan][5][/bold cyan] Atur File cookies.txt (opsional)\n"
        "[bold green][6][/bold green] Mulai Ambil Transkrip\n"
        "[bold red][0][/bold red] Keluar"
    )
    console.print(Panel(menu_text, title="[bold]Menu[/bold]", border_style="white", box=box.ROUNDED))


def show_success(message: str) -> None:
    console.print(f"\n[bold green]✓ Berhasil:[/bold green] {message}")


def show_error(message: str) -> None:
    console.print(f"\n[bold red]✗ Gagal:[/bold red] {message}")


def show_warning(message: str) -> None:
    console.print(f"\n[bold yellow]! Perhatian:[/bold yellow] {message}")


def pause() -> None:
    console.input("\n[dim]Tekan Enter untuk kembali ke menu...[/dim]")