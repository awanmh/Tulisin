# Tulisin

CLI sederhana berbasis Python untuk mengekstrak transkrip (subtitle) video YouTube dengan antarmuka terminal interaktif yang rapi.

## Fitur

- Ekstrak `video_id` dari berbagai format URL YouTube (`watch?v=`, `youtu.be/`, `shorts/`, `embed/`, atau ID langsung).
- Prioritas bahasa transkrip yang dapat disesuaikan (default: `id, en`).
- Pilihan format output: `.txt`, `.srt`, dan `.json`.
- Antarmuka terminal interaktif menggunakan `rich`.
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
5. Memulai pengambilan transkrip.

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
