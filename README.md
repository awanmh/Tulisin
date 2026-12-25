# Tulisin

CLI sederhana berbasis Python untuk mengekstrak transkrip (subtitle) video YouTube dengan antarmuka terminal interaktif yang rapi.

## Fitur

- Ekstrak `video_id` dari berbagai format URL YouTube (`watch?v=`, `youtu.be/`, `shorts/`, `embed/`, atau ID langsung).
- Prioritas bahasa transkrip yang dapat disesuaikan (default: `id, en`).
- Pilihan format output: `.txt`, `.srt`, dan `.json`.
- Antarmuka terminal interaktif menggunakan `rich`.
- Penanganan rate-limit (`IpBlocked` / `RequestBlocked`) dengan retry ringan dan fallback otomatis ke `yt-dlp`.
- Dukungan opsional file `cookies.txt` untuk fallback `yt-dlp`.
- Arsitektur modular dengan `src/` layout dan penanganan error terstruktur.

## Instalasi

```bash
git clone <url-repo-anda>
cd Tulisin
pip install -e .
```

## Cara Menjalankan

Jalankan perintah berikut dari terminal mana pun:

```bash
tulisin
```

Atau jalankan sebagai modul Python:

```bash
python -m tulisin
```

Di menu interaktif, Anda dapat:
1. Memasukkan link video YouTube.
2. Mengubah direktori penyimpanan (default: `./output`).
3. Mengubah prioritas bahasa (contoh: `id,en`).
4. Memilih format output (`txt`, `srt`, atau `json`).
5. Mengatur path file `cookies.txt` secara opsional (digunakan saat fallback `yt-dlp` aktif).
6. Memulai pengambilan transkrip.

## Fallback `yt-dlp` & `cookies.txt`

Jika `youtube-transcript-api` terkena rate-limit atau pemblokiran IP (`IpBlocked` / `RequestBlocked`), `tulisin` akan otomatis mencoba mengambil subtitle menggunakan `yt-dlp` (pastikan sudah ter-install via `pip install -e .` atau `pip install yt-dlp`). Jika diperlukan, Anda dapat mengekspor cookies browser ke format Netscape (`cookies.txt`) dan memasukkannya lewat menu `[5]` sebelum menjalankan pengambilan transkrip.

## Contoh Struktur Output

```text
output/
├── byotrp2mM_s.txt
├── byotrp2mM_s.srt
└── byotrp2mM_s.json
```

## Pengujian

```bash
pytest
```
