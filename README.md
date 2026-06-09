# BI Harga Pangan Scraper

Aplikasi Single Page Application (SPA) internal untuk mengekstrak data dari portal `bi.go.id/hargapangan` secara otomatis menggunakan **Playwright** dan mengunduh hasilnya dalam format CSV.

---

## Daftar Isi
1. [Fitur Utama](#fitur-utama)
2. [Arsitektur Sistem](#arsitektur-sistem)
3. [Prasyarat Sistem](#prasyarat-sistem)
4. [Cara Menjalankan (Lokal tanpa Docker - Sangat Disarankan untuk Windows)](#cara-menjalankan-lokal-tanpa-docker)
5. [Cara Menjalankan (Dengan Docker)](#cara-menjalankan-dengan-docker)
6. [Struktur Folder](#struktur-folder)
7. [Troubleshooting & Log](#troubleshooting--log)

---

## Fitur Utama
- **Antarmuka Minimalis:** Form HTML5 statis yang mereplikasi seluruh filter di portal BI.
- **Scraping Otomatis:** Otomatisasi navigasi dan pengambilan data tabular menggunakan *Playwright Headless*.
- **Unduh CSV:** Hasil ekstraksi data diubah formatnya ke dalam CSV yang *Excel-friendly* lengkap dengan penanda BOM (Byte Order Mark) agar karakter khusus tidak rusak.
- **Pencegah Banjir Request:** Backend memiliki manajemen *semaphore* bawaan yang membatasi eksekusi Playwright secara paralel.

## Arsitektur Sistem
Aplikasi ini dibagi menjadi 2 layer utama:
1. **Frontend (`frontend/index.html`):** Berisi logika antarmuka menggunakan Vanilla JS. Melakukan *state management* sederhana untuk tombol *Loading/Success/Error* dan menangani unduhan Blob untuk CSV.
2. **Backend (`backend/main.py`):** REST API dibangun di atas **FastAPI**. Begitu endpoint `/api/scrape` dipanggil, modul `scraper.py` menjalankan browser Chromium headless, menavigasi portal BI, memilih *dropdown*, menekan pencarian, menunggui respons tabel AJAX dari BI, mengambil sel-sel datanya, lalu `csv_converter.py` merangkainya menjadi string CSV utuh.

---

## Prasyarat Sistem
Jika menjalankan secara **lokal**:
- OS: Windows 10/11, macOS, atau Linux.
- **Python 3.10+** (Pastikan `python` dan `pip` sudah masuk dalam environment variable/PATH).

Jika menjalankan dengan **Docker**:
- **Docker Desktop** atau Docker Engine & Docker Compose.

---

## Cara Menjalankan (Lokal Tanpa Docker)
Bagi pengguna Windows, kami telah menyediakan skrip automasi `pihps.bat` yang menyederhanakan segalanya.

1. Buka **PowerShell** atau **Command Prompt**.
2. Masuk ke folder proyek ini.
3. Jalankan perintah:
   ```powershell
   .\pihps start
   ```

**Apa yang dilakukan skrip ini?**
- Mengecek apakah ada *virtual environment* Python (folder `backend/venv`). Jika belum ada, otomatis akan dibuat.
- Mengaktifkan `venv`.
- Meng-install dependensi Python (FastAPI, Playwright, dll).
- Meng-install internal browser (Chromium) yang dibutuhkan Playwright.
- Menghidupkan server web lokal di *port* 8000.

4. Buka browser (Chrome/Edge/Firefox) dan akses: **http://localhost:8000**

---

## Cara Menjalankan (Dengan Docker)
Bagi Anda yang menyukai lingkungan terisolasi penuh:

1. Pastikan Docker Engine / Docker Desktop sudah *running*.
2. Jalankan perintah berikut di terminal:
   ```bash
   docker-compose up --build -d
   ```
3. Akses antarmuka di **http://localhost:8000**.
4. Untuk menghentikan sistem Docker: `docker-compose down`.

---

## Struktur Folder

```text
pihps-scraper/
├── backend/
│   ├── main.py              # Endpoint utama (FastAPI) & CORS
│   ├── scraper.py           # Otomatisasi bot (Playwright)
│   ├── dom_selectors.py     # Kumpulan CSS Selectors portal BI
│   ├── models.py            # Skema validasi API Request (Pydantic)
│   ├── exceptions.py        # Kelas-kelas error kustom
│   ├── csv_converter.py     # Logika pembuat struktur CSV
│   └── requirements.txt     # Daftar package Python
├── frontend/
│   ├── index.html           # UI utama, inline CSS & JavaScript
│   └── kabupaten_data.js    # Data mapping statis Provinsi -> Kabupaten
├── logs/                    # Folder auto-generate jika scraper error
├── Dockerfile               # Instruksi build image server (Linux)
├── docker-compose.yml       # Konfigurasi container
└── pihps.bat                # Shortcut script untuk startup Windows
```

---

## Troubleshooting & Log

Aplikasi web scraper sangat bergantung pada konsistensi elemen web dari portal sasaran (`bi.go.id`). 
- **Jika aplikasi terus menerus loading atau memunculkan pesan error "Struktur halaman website... telah berubah":**
  Portal BI kemungkinan telah mengubah layout HTML mereka. Anda dapat mengecek log server atau melihat gambar tangkapan layar (screenshot) yang otomatis tersimpan di dalam folder `logs/` pada saat proses `Playwright` gagal/timeout. Hal ini memudahkan Anda mendiagnosis pada tahapan mana *bot* terjebak.
- **Perbaikan DOM:** Jika tata letak berubah, perbarui ID/Class CSS yang diperlukan di file `backend/dom_selectors.py` tanpa mengotak-atik *core logic* pada skrip.
