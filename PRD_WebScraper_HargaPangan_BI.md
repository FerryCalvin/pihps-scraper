# Product Requirements Document (PRD)
## Aplikasi Web Scraper Harga Pangan — Bank Indonesia
**Versi:** 1.0.0
**Tanggal:** 09 Juni 2026
**Status:** Final — Siap untuk Pengembangan
**Penulis:** Senior Product Manager & System Architect
**Target Pembaca:** Software Engineer, QA Engineer, DevOps Engineer

---

## Daftar Isi

1. [Executive Summary & Objective](#1-executive-summary--objective)
2. [Scope of Work](#2-scope-of-work)
3. [User Flow & UI/UX Requirements](#3-user-flow--uiux-requirements)
4. [Functional Requirements — Frontend](#4-functional-requirements--frontend)
5. [Functional Requirements — Backend](#5-functional-requirements--backend)
6. [Non-Functional Requirements](#6-non-functional-requirements)
7. [Edge Cases & Error Handling](#7-edge-cases--error-handling)
8. [Rekomendasi Tech Stack & Arsitektur](#8-rekomendasi-tech-stack--arsitektur)
9. [Struktur Proyek & Panduan Implementasi](#9-struktur-proyek--panduan-implementasi)
10. [Definisi "Done" (Acceptance Criteria)](#10-definisi-done-acceptance-criteria)

---

## 1. Executive Summary & Objective

### 1.1 Latar Belakang

Bank Indonesia (BI) menyediakan data harga komoditas pangan secara publik melalui portal `bi.go.id/hargapangan`. Portal tersebut menampilkan data harga berbagai komoditas di seluruh Indonesia berdasarkan parameter tertentu (komoditas, jenis pasar, wilayah, periode, dll.). Data ini sangat bernilai bagi tim analis, ekonom, dan pemangku kepentingan lainnya untuk pemantauan inflasi, riset kebijakan, dan analisis pasar.

Namun, portal BI **tidak menyediakan fitur ekspor data secara langsung** (misalnya tidak ada tombol "Download CSV" atau akses API publik). Pengumpulan data secara manual berarti pengguna harus memilih filter, menunggu tabel ter-render, lalu menyalin data secara manual — proses yang memakan waktu, rawan kesalahan, dan tidak skalabel.

### 1.2 Pernyataan Masalah

Tim internal membutuhkan cara yang **cepat, akurat, dan berulang** untuk mengekstrak data tabel dari portal harga pangan BI sesuai parameter yang diinginkan, tanpa proses manual yang repetitif, dan tanpa memerlukan keahlian teknis di sisi pengguna.

### 1.3 Tujuan Produk

Membangun sebuah **aplikasi web internal berbasis Single Page Application (SPA)** yang:

1. Menyediakan antarmuka form yang intuitif dan mereplikasi semua opsi filter yang tersedia di portal `bi.go.id/hargapangan`.
2. Secara otomatis menjalankan proses *web scraping* menggunakan Playwright di sisi server ketika pengguna menekan tombol submit.
3. Mengembalikan seluruh data hasil scraping kepada pengguna dalam format file **CSV** yang dapat diunduh langsung.

### 1.4 Metrik Keberhasilan

| Metrik | Target |
|---|---|
| Waktu total dari klik submit hingga file CSV tersedia | ≤ 60 detik (kondisi normal) |
| Akurasi data yang diekstrak vs. data yang ditampilkan di portal BI | 100% |
| Tingkat keberhasilan proses scraping per request | ≥ 95% |
| Pengguna mampu mengoperasikan aplikasi tanpa pelatihan | Ya |

---

## 2. Scope of Work

### 2.1 In-Scope (Termasuk dalam Lingkup Pekerjaan)

- Desain dan pengembangan **Single Page Application (SPA)** berbasis web.
- Form input dengan 7 (tujuh) parameter filter + 1 (satu) tombol submit.
- Dropdown Kabupaten/Kota yang **bersifat dinamis** dan berubah sesuai pilihan Provinsi.
- Backend API endpoint tunggal yang menerima parameter dari frontend.
- Integrasi dengan library **Playwright** (mode headless) untuk mengotomatisasi navigasi dan ekstraksi data dari `bi.go.id/hargapangan`.
- Konversi data hasil scraping dari format internal (JSON/Array) ke format **CSV**.
- Mekanisme **unduhan file CSV** langsung dari antarmuka web.
- Penanganan status loading/progress di antarmuka frontend selama proses berjalan.
- Penanganan error dengan pesan yang informatif bagi pengguna.

### 2.2 Out-of-Scope (Di Luar Lingkup Pekerjaan)

- **Tidak ada sistem autentikasi atau login.** Aplikasi dapat diakses langsung (bersifat internal, perlindungan akses diserahkan kepada kebijakan jaringan/infrastruktur, misalnya VPN atau IP whitelisting).
- **Tidak ada database persisten.** Aplikasi bersifat *stateless*; data hasil scraping hanya diproses di memori (*in-memory*) dan langsung dikembalikan ke client sebagai file, tanpa disimpan di disk server maupun database.
- **Tidak ada histori scraping atau dasbor riwayat.**
- **Tidak ada penjadwalan otomatis (scheduling/cronjob).** Scraping hanya berjalan atas permintaan pengguna (*on-demand*).
- **Tidak ada fitur scraping multi-halaman atau scraping paralel** untuk beberapa set parameter sekaligus.
- **Tidak ada antarmuka Command Line Interface (CLI).** Seluruh interaksi dilakukan melalui antarmuka web.
- **Tidak ada integrasi langsung ke sistem lain** (misalnya Google Sheets, database, atau email).

---

## 3. User Flow & UI/UX Requirements

### 3.1 Alur Pengguna Lengkap (End-to-End)

```
[1] Pengguna membuka URL aplikasi di browser
         │
         ▼
[2] SPA ter-load → Form input tampil dengan nilai default
    (Semua dropdown telah ter-populate dengan opsi)
         │
         ▼
[3] Pengguna memilih/mengubah parameter pada form:
    - Komoditas
    - Jenis Pasar
    - Provinsi → (memicu refresh dropdown Kabupaten/Kota)
    - Kabupaten/Kota
    - Periode Perbandingan
    - Jenis Informasi Harga
    - Tanggal
         │
         ▼
[4] Pengguna menekan tombol "Mulai Scraping"
         │
         ▼
[5] Frontend: Tombol di-DISABLE, indikator loading ditampilkan,
    pesan status "Menghubungi server..." muncul.
    Frontend mengirim HTTP POST request ke backend API.
         │
         ▼
[6] Backend: Menerima request → Mem-parsing parameter →
    Menginisialisasi Playwright (headless browser) →
    Mengunjungi bi.go.id/hargapangan → Mengisi semua filter
    sesuai parameter → Menekan tombol cari di portal BI →
    Menunggu tabel data ter-render (wait_for_selector) →
    Mengekstrak semua baris data dari tabel
         │
         ▼
[7] Frontend: Menampilkan pesan status progress (opsional,
    via polling atau SSE) — mis. "Browser sedang memuat data..."
         │
         ┌─────────────────────┴──────────────────────┐
         │ Sukses                                       │ Gagal
         ▼                                             ▼
[8a] Backend mengembalikan data                 [8b] Backend mengembalikan
     dalam format JSON                               pesan error terstruktur
         │                                                │
         ▼                                                ▼
[9a] Frontend: Loading berhenti →               [9b] Frontend: Loading berhenti →
     Tombol "Download CSV" muncul →                  Pesan error informatif
     Pengguna menekan tombol →                        ditampilkan kepada
     File CSV terunduh otomatis                       pengguna → Tombol
                                                      submit di-ENABLE kembali
```

### 3.2 Spesifikasi UI — Layout & Komponen

Antarmuka dirancang **minimalis dan fungsional**. Berikut spesifikasi tiap komponen:

#### 3.2.1 Header Halaman
- Judul: `"Scraper Harga Pangan — Bank Indonesia"`
- Subjudul/deskripsi singkat: `"Sumber data: bi.go.id/hargapangan"`

#### 3.2.2 Form Input

Seluruh elemen form ditampilkan dalam satu card/panel. Urutan tampilan dari atas ke bawah:

| No. | Label Form | Tipe Input | Nama Field (API) | Nilai Default |
|---|---|---|---|---|
| 1 | Komoditas | Dropdown `<select>` | `komoditas` | `"Beras"` (item pertama) |
| 2 | Jenis Pasar | Dropdown `<select>` | `jenis_pasar` | `"Pasar Tradisional"` |
| 3 | Provinsi | Dropdown `<select>` | `provinsi` | `"Semua Provinsi"` |
| 4 | Kabupaten/Kota | Dropdown `<select>` | `kabupaten_kota` | `"Semua Kabupaten/Kota"` |
| 5 | Periode Perbandingan | Dropdown `<select>` | `periode` | `"Day to Day (DTD)"` |
| 6 | Jenis Informasi Harga | Dropdown `<select>` | `jenis_info` | `"Harga"` |
| 7 | Tanggal | Date Picker `<input type="date">` | `tanggal` | Hari ini (format: `YYYY-MM-DD`) |
| 8 | — | Tombol Submit | — | Label: `"Mulai Scraping"` |

#### 3.2.3 Opsi Nilai Dropdown

Nilai-nilai dropdown berikut dihardcode di frontend berdasarkan referensi portal BI. Apabila portal BI menambah opsi baru, frontend perlu diperbarui secara manual.

**Komoditas** (contoh — sesuaikan dengan portal aktual):
```
Beras, Bawang Merah, Bawang Putih, Cabai Merah Keriting, Cabai Merah Besar,
Cabai Rawit Merah, Daging Sapi, Daging Ayam Ras, Telur Ayam Ras, Gula Pasir,
Minyak Goreng, Tepung Terigu, Ikan Bandeng, Ikan Kembung, Ikan Tongkol/Tuna/Cakalang
```

**Jenis Pasar:**
```
Pasar Tradisional, Pasar Modern
```

**Provinsi:**
```
Semua Provinsi, Aceh, Sumatera Utara, Sumatera Barat, Riau, Jambi,
Sumatera Selatan, Bengkulu, Lampung, Kepulauan Bangka Belitung,
Kepulauan Riau, DKI Jakarta, Jawa Barat, Jawa Tengah,
DI Yogyakarta, Jawa Timur, Banten, Bali, Nusa Tenggara Barat,
Nusa Tenggara Timur, Kalimantan Barat, Kalimantan Tengah,
Kalimantan Selatan, Kalimantan Timur, Kalimantan Utara,
Sulawesi Utara, Sulawesi Tengah, Sulawesi Selatan, Sulawesi Tenggara,
Gorontalo, Sulawesi Barat, Maluku, Maluku Utara,
Papua Barat, Papua
```

**Kabupaten/Kota:** Bersifat dinamis (lihat Seksi 4.3 — Logika Dinamis Dropdown).

**Periode Perbandingan:**
```
Day to Day (DTD), Week to Week (WTW), Month to Month (MTM), Year on Year (YoY)
```

**Jenis Informasi Harga:**
```
Harga, Perubahan Harga, Persentase Perubahan
```

#### 3.2.4 Area Status & Aksi Pasca-Scraping

Di bawah form, terdapat area dinamis yang menampilkan:
- **State Default:** Kosong / tidak ada elemen yang tampil.
- **State Loading:** Spinner animasi + teks pesan status (mis. `"Playwright sedang mengambil data, harap tunggu..."`).
- **State Sukses:** Hilangkan spinner → Tampilkan tombol `"⬇ Download CSV"` (warna hijau) + informasi ringkas: jumlah baris data yang berhasil diekstrak.
- **State Error:** Hilangkan spinner → Tampilkan kotak pesan error (warna merah/oranye) berisi pesan error yang dapat dipahami pengguna.

#### 3.2.5 Perilaku Tombol Submit

- **Kondisi Normal (Idle):** Tombol aktif, berwarna biru/primer.
- **Kondisi Loading:** Tombol **di-disable** (`disabled` attribute ditambahkan) dan labelnya berubah menjadi `"Sedang Memproses..."`. Ini mencegah pengguna mengirim permintaan duplikat.
- **Kondisi Pasca-Respons (Sukses/Error):** Tombol **di-enable kembali**, label kembali ke `"Mulai Scraping"`.

---

## 4. Functional Requirements — Frontend

### 4.1 Teknologi Frontend

Frontend diimplementasikan menggunakan **HTML5 + Vanilla JavaScript (ES6+) + CSS3**. Tidak diperlukan framework JavaScript berat (React, Vue, Angular) karena sifat aplikasinya yang sederhana dan merupakan SPA satu halaman statis. Seluruh kode frontend dapat ditempatkan dalam satu file `index.html`.

### 4.2 Inisialisasi Halaman

Saat halaman pertama kali dimuat (`DOMContentLoaded`):
1. Semua dropdown di-populate dengan opsi hardcoded (lihat Seksi 3.2.3).
2. Nilai default untuk setiap field diterapkan.
3. Date picker diatur ke tanggal hari ini.
4. Dropdown Kabupaten/Kota diisi dengan opsi default: `["Semua Kabupaten/Kota"]` dan di-disable karena Provinsi masih "Semua Provinsi".

### 4.3 Logika Dinamis Dropdown Kabupaten/Kota

Dropdown Kabupaten/Kota harus merespons perubahan pada dropdown Provinsi:

```javascript
// Pseudocode logika
provinsiDropdown.addEventListener('change', function() {
    const selectedProvinsi = this.value;

    if (selectedProvinsi === 'Semua Provinsi') {
        // Reset dan disable dropdown kabupaten
        kabupatenDropdown.innerHTML = '<option value="">Semua Kabupaten/Kota</option>';
        kabupatenDropdown.disabled = true;
    } else {
        kabupatenDropdown.disabled = false;
        // Cari data kabupaten dari mapping lokal (JS object)
        const kabupatenList = KABUPATEN_DATA[selectedProvinsi] || [];
        kabupatenDropdown.innerHTML = '<option value="">Semua Kabupaten/Kota</option>';
        kabupatenList.forEach(kab => {
            kabupatenDropdown.innerHTML += `<option value="${kab}">${kab}</option>`;
        });
    }
});
```

Data mapping Provinsi → Kabupaten/Kota disimpan sebagai **JavaScript object (konstanta)** di dalam file frontend. Data ini direplikasi dari opsi yang tersedia di portal BI.

> **Catatan untuk Engineer:** Mapping data Kabupaten/Kota per Provinsi cukup besar. Disarankan untuk meletakkannya di file `kabupaten_data.js` terpisah yang di-include ke `index.html`, atau sebagai endpoint API ringan `GET /api/kabupaten?provinsi={nama}` jika data perlu dikelola secara terpusat.

### 4.4 Proses Submit Form & Komunikasi dengan Backend

```javascript
// Pseudocode alur submit
submitButton.addEventListener('click', async function() {
    // 1. Kumpulkan semua nilai form
    const payload = {
        komoditas: document.getElementById('komoditas').value,
        jenis_pasar: document.getElementById('jenis_pasar').value,
        provinsi: document.getElementById('provinsi').value,
        kabupaten_kota: document.getElementById('kabupaten_kota').value,
        periode: document.getElementById('periode').value,
        jenis_info: document.getElementById('jenis_info').value,
        tanggal: document.getElementById('tanggal').value,
    };

    // 2. Set state: loading
    setUIState('loading');

    try {
        // 3. Kirim HTTP POST ke backend
        const response = await fetch('/api/scrape', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });

        if (!response.ok) {
            // Backend mengembalikan error (4xx/5xx)
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Terjadi kesalahan pada server.');
        }

        // 4. Respons sukses: data adalah text CSV
        const csvText = await response.text();
        const rowCount = csvText.split('\n').length - 2; // Kurangi header + baris kosong akhir

        // 5. Set state: sukses
        setUIState('success', { csvText, rowCount, payload });

    } catch (error) {
        // 6. Set state: error
        setUIState('error', { message: error.message });
    }
});
```

### 4.5 Mekanisme Download CSV

Ketika pengguna menekan tombol "Download CSV", sistem membuat objek `Blob` dari data teks CSV yang telah diterima dari backend, lalu memicu unduhan file secara programatik:

```javascript
function downloadCSV(csvText, filename) {
    // Tambahkan BOM untuk kompatibilitas Excel (karakter non-ASCII/Indonesia)
    const bom = '\uFEFF';
    const blob = new Blob([bom + csvText], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// Nama file: hargapangan_KOMODITAS_TANGGAL.csv
// Contoh: hargapangan_Beras_2026-06-09.csv
const filename = `hargapangan_${payload.komoditas}_${payload.tanggal}.csv`;
downloadCSV(csvText, filename);
```

> **Krusial:** BOM (`\uFEFF`) harus ditambahkan di awal file CSV agar Microsoft Excel dapat membuka file berisi karakter Indonesia (nama kota, komoditas, dll.) dengan encoding yang benar tanpa karakter rusak.

### 4.6 Manajemen State UI

Fungsi `setUIState(state, data)` mengontrol semua perubahan visual:

```javascript
function setUIState(state, data = {}) {
    const submitBtn = document.getElementById('submit-btn');
    const statusArea = document.getElementById('status-area');

    // Reset area status
    statusArea.innerHTML = '';
    submitBtn.disabled = false;
    submitBtn.textContent = 'Mulai Scraping';

    switch (state) {
        case 'loading':
            submitBtn.disabled = true;
            submitBtn.textContent = 'Sedang Memproses...';
            statusArea.innerHTML = `
                <div class="loading-indicator">
                    <span class="spinner"></span>
                    <p>Playwright sedang mengambil data dari portal BI, harap tunggu...</p>
                    <p class="hint">Proses ini mungkin memerlukan waktu 15-60 detik.</p>
                </div>`;
            break;

        case 'success':
            statusArea.innerHTML = `
                <div class="success-box">
                    <p>✅ Scraping berhasil! <strong>${data.rowCount} baris data</strong> berhasil diekstrak.</p>
                    <button id="download-btn" class="btn-download">⬇ Download CSV</button>
                </div>`;
            document.getElementById('download-btn').addEventListener('click', () => {
                const filename = `hargapangan_${data.payload.komoditas}_${data.payload.tanggal}.csv`;
                downloadCSV(data.csvText, filename);
            });
            break;

        case 'error':
            statusArea.innerHTML = `
                <div class="error-box">
                    <p>❌ Scraping Gagal</p>
                    <p>${data.message}</p>
                    <p class="hint">Silakan periksa koneksi internet dan coba kembali, atau hubungi administrator.</p>
                </div>`;
            break;
    }
}
```

---

## 5. Functional Requirements — Backend

### 5.1 Teknologi Backend

Backend menggunakan **Python** dengan framework **FastAPI**. Playwright dijalankan dalam mode **asynchronous** menggunakan library `playwright-python` (`async_playwright`).

### 5.2 Endpoint API

#### `POST /api/scrape`

**Deskripsi:** Menerima parameter filter dari frontend, menjalankan Playwright untuk mengambil data dari portal BI, dan mengembalikan data dalam format CSV.

**Request Body (JSON):**
```json
{
    "komoditas": "Beras",
    "jenis_pasar": "Pasar Tradisional",
    "provinsi": "Semua Provinsi",
    "kabupaten_kota": "Semua Kabupaten/Kota",
    "periode": "Day to Day (DTD)",
    "jenis_info": "Harga",
    "tanggal": "2026-06-09"
}
```

**Request Validation (Pydantic Model):**
```python
from pydantic import BaseModel
from datetime import date

class ScrapeRequest(BaseModel):
    komoditas: str
    jenis_pasar: str
    provinsi: str
    kabupaten_kota: str
    periode: str
    jenis_info: str
    tanggal: date  # Otomatis divalidasi sebagai format tanggal yang valid
```

**Response Sukses:**
- **HTTP Status:** `200 OK`
- **Content-Type:** `text/csv; charset=utf-8`
- **Body:** Konten file CSV (teks plain, delimiter koma)

**Response Error (Struktur JSON):**
- **HTTP Status:** `408 Request Timeout`, `503 Service Unavailable`, `422 Unprocessable Entity`, atau `500 Internal Server Error`
- **Body:**
```json
{
    "error_code": "TARGET_TIMEOUT",
    "detail": "Website Bank Indonesia tidak merespons dalam batas waktu yang ditentukan (60 detik). Kemungkinan website sedang down atau mengalami gangguan.",
    "suggestion": "Coba kembali beberapa menit kemudian, atau cek status bi.go.id secara manual."
}
```

#### `GET /api/kabupaten` *(Opsional, jika mapping tidak dihardcode di frontend)*

**Deskripsi:** Mengembalikan daftar kabupaten/kota untuk provinsi tertentu.

**Query Parameter:** `?provinsi=DKI+Jakarta`

**Response:**
```json
{
    "provinsi": "DKI Jakarta",
    "kabupaten_kota": ["Jakarta Pusat", "Jakarta Utara", "Jakarta Barat", "Jakarta Selatan", "Jakarta Timur", "Kepulauan Seribu"]
}
```

### 5.3 Logika Playwright — Detail Implementasi

Berikut adalah pseudocode mendetail yang merepresentasikan logika inti Playwright:

```python
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# Konstanta Timeout (dalam milidetik)
NAVIGATION_TIMEOUT = 30_000   # 30 detik untuk navigasi halaman
SELECTOR_TIMEOUT   = 60_000   # 60 detik untuk menunggu elemen form/tabel
ACTION_TIMEOUT     = 10_000   # 10 detik untuk interaksi (klik, pilih)

async def scrape_bi_harga_pangan(params: ScrapeRequest) -> list[dict]:
    """
    Menjalankan Playwright untuk mengekstrak data dari bi.go.id/hargapangan.
    Mengembalikan list of dict (baris data).
    Melemparkan exception jika terjadi kegagalan.
    """
    async with async_playwright() as p:
        # [LANGKAH 1] Luncurkan browser dalam mode headless
        browser = await p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage']  # Penting untuk environment Linux/Docker
        )
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            locale='id-ID',
            timezone_id='Asia/Jakarta'
        )
        page = await context.new_page()
        page.set_default_timeout(SELECTOR_TIMEOUT)

        try:
            # [LANGKAH 2] Navigasi ke URL target
            await page.goto(
                'https://www.bi.go.id/hargapangan',
                wait_until='networkidle',  # Tunggu hingga tidak ada request jaringan aktif
                timeout=NAVIGATION_TIMEOUT
            )

            # [LANGKAH 3] Tunggu form filter muncul di halaman
            # Selector aktual harus diverifikasi dengan inspeksi DOM portal BI
            await page.wait_for_selector('#filter-form', timeout=SELECTOR_TIMEOUT)

            # [LANGKAH 4] Isi dropdown Komoditas
            await page.select_option(
                '#dropdown-komoditas',  # Ganti dengan selector CSS aktual
                label=params.komoditas,
                timeout=ACTION_TIMEOUT
            )
            await page.wait_for_timeout(500)  # Jeda kecil untuk trigger event JS di portal BI

            # [LANGKAH 5] Isi dropdown Jenis Pasar
            await page.select_option('#dropdown-jenis-pasar', label=params.jenis_pasar)
            await page.wait_for_timeout(500)

            # [LANGKAH 6] Isi dropdown Provinsi
            await page.select_option('#dropdown-provinsi', label=params.provinsi)
            await page.wait_for_timeout(1000)  # Jeda lebih lama karena ini mungkin memicu AJAX load kabupaten

            # [LANGKAH 7] Isi dropdown Kabupaten/Kota (setelah Provinsi ter-load)
            # Tunggu dropdown kabupaten ter-update (via AJAX) sebelum memilih
            await page.wait_for_selector('#dropdown-kabupaten:not([disabled])', timeout=SELECTOR_TIMEOUT)
            await page.select_option('#dropdown-kabupaten', label=params.kabupaten_kota)
            await page.wait_for_timeout(500)

            # [LANGKAH 8] Isi dropdown Periode Perbandingan
            await page.select_option('#dropdown-periode', label=params.periode)
            await page.wait_for_timeout(500)

            # [LANGKAH 9] Isi dropdown Jenis Informasi Harga
            await page.select_option('#dropdown-jenis-info', label=params.jenis_info)
            await page.wait_for_timeout(500)

            # [LANGKAH 10] Isi input Tanggal
            # Portal BI menggunakan datepicker kustom; mungkin perlu klik + type
            tanggal_str = params.tanggal.strftime('%d/%m/%Y')  # Sesuaikan dengan format portal BI
            await page.fill('#input-tanggal', tanggal_str, timeout=ACTION_TIMEOUT)
            await page.wait_for_timeout(500)

            # [LANGKAH 11] Tekan tombol "Cari" di portal BI
            await page.click('#btn-cari', timeout=ACTION_TIMEOUT)

            # [LANGKAH 12] KRUSIAL — Tunggu tabel hasil ter-render
            # Ini adalah langkah paling kritis. Harus menunggu elemen tabel MUNCUL DI DOM
            # setelah request AJAX portal BI selesai.
            #
            # Strategi berlapis:
            # a) Tunggu loading indicator portal BI menghilang (jika ada)
            # b) Tunggu tabel data muncul
            #
            # Opsi A: Jika portal BI memiliki elemen loading spinner
            try:
                await page.wait_for_selector('.loading-overlay', state='hidden', timeout=5000)
            except PlaywrightTimeoutError:
                pass  # Tidak ada loading overlay, lanjutkan

            # Opsi B: Tunggu elemen tabel hasil muncul
            # Gunakan salah satu selector berikut (verifikasi dengan inspeksi DOM):
            # - '#tabel-hasil > tbody > tr'    — baris pertama tabel
            # - '.result-table tr.data-row'    — semua baris data
            table_selector = '#tabel-hasil tbody tr'

            # Tunggu setidaknya SATU baris tabel muncul
            await page.wait_for_selector(table_selector, state='visible', timeout=SELECTOR_TIMEOUT)

            # [LANGKAH 13] Periksa apakah tabel berisi data atau pesan "tidak ada data"
            # Beberapa portal menampilkan baris khusus saat data kosong
            no_data_selector = '.no-data-message, td.empty-table'  # Sesuaikan
            no_data_element = await page.query_selector(no_data_selector)

            if no_data_element:
                # Data kosong untuk filter ini — ini bukan error, ini kondisi valid
                raise EmptyDataException(
                    f"Tidak ada data untuk parameter yang dipilih "
                    f"(Komoditas: {params.komoditas}, Tanggal: {params.tanggal})."
                )

            # [LANGKAH 14] Ekstraksi data dari tabel
            rows_data = []

            # Ambil header tabel
            headers = await page.eval_on_selector_all(
                '#tabel-hasil thead th',
                'elements => elements.map(el => el.innerText.trim())'
            )

            # Ambil semua baris data
            table_rows = await page.query_selector_all(table_selector)

            for row in table_rows:
                cells = await row.query_selector_all('td')
                row_values = []
                for cell in cells:
                    text = await cell.inner_text()
                    row_values.append(text.strip())

                if row_values:  # Skip baris kosong
                    row_dict = dict(zip(headers, row_values))
                    rows_data.append(row_dict)

            if not rows_data:
                raise EmptyDataException("Tabel ditemukan tetapi tidak ada baris data yang dapat diekstrak.")

            return rows_data

        except PlaywrightTimeoutError as e:
            raise ScrapingTimeoutException(str(e))
        except EmptyDataException:
            raise  # Re-raise, ditangani di layer atas
        except Exception as e:
            raise ScrapingException(f"Terjadi kesalahan tidak terduga saat scraping: {str(e)}")
        finally:
            await browser.close()
```

### 5.4 Logika Konversi Data ke CSV

```python
import csv
import io

def convert_to_csv(data: list[dict], params: ScrapeRequest) -> str:
    """
    Mengkonversi list of dict menjadi string CSV.
    Menambahkan metadata header di baris pertama.
    """
    if not data:
        return ""

    output = io.StringIO()

    # Baris metadata (opsional, namun sangat berguna)
    output.write(f"# Sumber: bi.go.id/hargapangan\n")
    output.write(f"# Komoditas: {params.komoditas} | Pasar: {params.jenis_pasar} | ")
    output.write(f"Provinsi: {params.provinsi} | Tanggal: {params.tanggal}\n")

    # Tulis data menggunakan csv.DictWriter
    fieldnames = list(data[0].keys())
    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames,
        lineterminator='\n',
        quoting=csv.QUOTE_MINIMAL
    )

    writer.writeheader()
    writer.writerows(data)

    csv_content = output.getvalue()
    output.close()

    return csv_content
```

### 5.5 FastAPI Endpoint — Implementasi Lengkap

```python
import os
import sys
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# Fix untuk Playwright di Windows (NotImplementedError: asyncio.create_subprocess_exec)
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Inisialisasi Semaphore untuk membatasi browser konkuren
scraping_semaphore = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global scraping_semaphore
    scraping_semaphore = asyncio.Semaphore(3)  # Maksimal 3 instance
    yield

app = FastAPI(title="BI Harga Pangan Scraper", lifespan=lifespan)

# CORS — izinkan request dari origin frontend yang sama
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Di production: ganti dengan domain spesifik
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

# Resolusi path absolut untuk folder frontend (mencegah error RuntimeError: Directory 'frontend' does not exist)
BASE_DIR = Path(__file__).resolve().parent.parent
frontend_path = BASE_DIR / "frontend"

# Sajikan file frontend statis
app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")

@app.post("/api/scrape")
async def scrape_endpoint(request: ScrapeRequest):
    try:
        # Jalankan scraping (async)
        data = await scrape_bi_harga_pangan(request)

        # Konversi ke CSV
        csv_content = convert_to_csv(data, request)

        # Kembalikan sebagai plain text CSV
        return PlainTextResponse(
            content=csv_content,
            status_code=200,
            headers={
                "Content-Disposition": f"attachment; filename=hargapangan_{request.komoditas}_{request.tanggal}.csv"
            }
        )

    except ScrapingTimeoutException as e:
        return JSONResponse(
            status_code=408,
            content={
                "error_code": "TARGET_TIMEOUT",
                "detail": "Website Bank Indonesia tidak merespons dalam batas waktu yang ditentukan.",
                "suggestion": "Coba kembali beberapa menit kemudian."
            }
        )
    except EmptyDataException as e:
        return JSONResponse(
            status_code=200,  # Ini bukan error sistem, data memang kosong
            content={
                "error_code": "EMPTY_DATA",
                "detail": str(e),
                "suggestion": "Coba ubah parameter filter atau pilih tanggal yang berbeda."
            }
        )
    except SelectorNotFoundException as e:
        return JSONResponse(
            status_code=503,
            content={
                "error_code": "DOM_CHANGED",
                "detail": "Struktur halaman website Bank Indonesia telah berubah. Aplikasi ini memerlukan pembaruan.",
                "suggestion": "Hubungi administrator untuk memperbarui selector Playwright."
            }
        )
    except ScrapingException as e:
        return JSONResponse(
            status_code=500,
            content={
                "error_code": "SCRAPING_ERROR",
                "detail": str(e),
                "suggestion": "Coba kembali. Jika masalah berlanjut, hubungi administrator."
            }
        )
```

---

## 6. Non-Functional Requirements

### 6.1 Performa

| Aspek | Target | Catatan |
|---|---|---|
| Response time (kondisi normal) | ≤ 60 detik | Bergantung pada kecepatan respons portal BI |
| Response time (kondisi optimal) | ≤ 30 detik | Jaringan baik + portal BI responsif |
| Maksimum baris data yang dapat diekstrak | ≥ 1.000 baris | Per satu request scraping |
| Ukuran file CSV yang dihasilkan | ≤ 10 MB | Untuk data normal |
| Simultaneous users | ≥ 5 pengguna konkuren | Tiap request menjalankan browser instance terpisah |

### 6.2 Timeout & Batas Waktu

Konfigurasi timeout harus dapat di-set melalui environment variable untuk memudahkan penyesuaian:

```
PLAYWRIGHT_NAVIGATION_TIMEOUT=30000   # ms — timeout navigasi halaman
PLAYWRIGHT_SELECTOR_TIMEOUT=60000    # ms — timeout menunggu elemen
PLAYWRIGHT_ACTION_TIMEOUT=10000      # ms — timeout interaksi (klik/pilih)
FASTAPI_REQUEST_TIMEOUT=120000       # ms — total timeout request ke API
```

### 6.3 Concurrency & Resource Management

- Setiap request API menginisialisasi **satu instance browser Playwright** dan menutupnya setelah selesai (menggunakan `finally` block).
- Untuk menghindari kelebihan beban server, terapkan **semaphore** untuk membatasi jumlah browser yang berjalan bersamaan. Perhatikan bahwa di FastAPI terbaru, inisialisasi semaphore harus dilakukan di dalam `lifespan` event (lihat seksi 5.5) agar terikat pada event loop yang benar:

```python
async def scrape_with_limit(params):
    # scraping_semaphore diinisialisasi pada fungsi lifespan FastAPI
    async with scraping_semaphore:
        return await scrape_bi_harga_pangan(params)
```

### 6.4 Keamanan

- **Input Validation:** Semua input dari frontend divalidasi menggunakan Pydantic sebelum diteruskan ke Playwright.
- **No Code Injection Risk:** Playwright menggunakan `select_option(label=...)` dan `fill(...)` yang aman; tidak ada interpolasi string berbahaya ke DOM.
- **Rate Limiting (Opsional):** Pertimbangkan menggunakan `slowapi` di FastAPI untuk membatasi request per IP jika aplikasi diakses dari jaringan publik.
- **User-Agent:** Playwright dikonfigurasi dengan User-Agent yang realistis (browser sungguhan) untuk meminimalkan kemungkinan diblokir oleh WAF portal BI.

### 6.5 Ketersediaan & Logging

- Setiap request dan hasilnya di-log ke console/file menggunakan Python `logging` module.
- Format log: `[TIMESTAMP] [LEVEL] [REQUEST_ID] [PARAMS] [STATUS] [DURATION_MS]`
- Playwright dapat dikonfigurasi untuk menyimpan **screenshot** saat terjadi error untuk memudahkan debugging:

```python
# Di dalam except block, sebelum menutup browser
await page.screenshot(path=f"logs/error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
```

---

## 7. Edge Cases & Error Handling

### 7.1 Matriks Skenario Error Lengkap

| # | Skenario | Deteksi | Respons Backend | Respons Frontend |
|---|---|---|---|---|
| E1 | Portal BI tidak dapat diakses (down) | `PlaywrightTimeoutError` saat `goto()` | HTTP 408, `error_code: TARGET_TIMEOUT` | Pesan: "Portal Bank Indonesia tidak dapat dijangkau." |
| E2 | Portal BI sangat lambat (timeout sebelum form muncul) | `PlaywrightTimeoutError` saat `wait_for_selector('#filter-form')` | HTTP 408, `error_code: TARGET_TIMEOUT` | Pesan: "Halaman portal BI tidak merespons dalam waktu 60 detik." |
| E3 | Struktur DOM berubah (selector form tidak ditemukan) | `PlaywrightTimeoutError` + selector tidak match | HTTP 503, `error_code: DOM_CHANGED` | Pesan: "Struktur website BI telah berubah. Aplikasi memerlukan pembaruan." |
| E4 | Tabel hasil tidak muncul setelah klik cari | `PlaywrightTimeoutError` saat `wait_for_selector(table_selector)` | HTTP 408, `error_code: TABLE_LOAD_TIMEOUT` | Pesan: "Data tidak berhasil dimuat dari portal BI." |
| E5 | Data kosong (filter tidak menghasilkan data) | Elemen `.no-data` ditemukan ATAU tabel kosong | HTTP 200, `error_code: EMPTY_DATA` | Pesan: "Tidak ada data untuk parameter yang dipilih. Coba ubah filter." |
| E6 | Nilai form tidak valid / tanggal di masa depan | Validasi Pydantic gagal | HTTP 422, `error_code: VALIDATION_ERROR` | Pesan: "Parameter tidak valid: [detail dari Pydantic]" |
| E7 | Server tidak dapat menjalankan Playwright (mis. chromium tidak terinstall) | `Exception` saat `launch()` | HTTP 500, `error_code: BROWSER_ERROR` | Pesan: "Terjadi kesalahan konfigurasi server. Hubungi administrator." |
| E8 | Terlalu banyak request bersamaan (semaphore penuh) | Semaphore tidak tersedia segera | HTTP 503, `error_code: SERVER_BUSY` | Pesan: "Server sedang sibuk memproses permintaan lain. Coba beberapa saat lagi." |
| E9 | Portal BI mendeteksi bot dan memblokir request | Halaman redirect ke halaman captcha/error | Deteksi URL redirect + screenshot | HTTP 503, `error_code: BOT_DETECTED` | Pesan: "Akses ke portal BI diblokir sementara. Tunggu beberapa menit." |
| E10 | Koneksi internet server putus di tengah scraping | Berbagai `NetworkError` Playwright | HTTP 500, `error_code: NETWORK_ERROR` | Pesan: "Koneksi jaringan terputus saat proses berlangsung." |

### 7.2 Detail Implementasi Setiap Skenario

#### Skenario E3 — Deteksi Perubahan DOM (Kritis)

Ini adalah salah satu risiko paling umum dalam proyek web scraping. Portal BI dapat melakukan redesign atau update yang mengubah selector CSS/ID elemen.

**Strategi Mitigasi:**
1. **Gunakan selector yang paling stabil.** Prioritaskan `id` > `name` attribute > CSS class yang spesifik. Hindari selector berbasis posisi (`:nth-child`) karena sangat rapuh.
2. **Dokumentasikan semua selector** yang digunakan dalam file konfigurasi terpisah (`selectors.py`), bukan hardcoded di dalam fungsi scraping:

```python
# selectors.py — Mudah diperbarui tanpa mengubah logika utama
SELECTORS = {
    "form_filter":          "#filter-form",
    "dropdown_komoditas":   "select[name='komoditas']",
    "dropdown_jenis_pasar": "select[name='jenispasar']",
    "dropdown_provinsi":    "select[name='provinsi']",
    "dropdown_kabupaten":   "select[name='kabupaten']",
    "dropdown_periode":     "select[name='periode']",
    "dropdown_jenis_info":  "select[name='jenisinfo']",
    "input_tanggal":        "input[name='tanggal']",
    "btn_cari":             "button[type='submit'].btn-cari",
    "tabel_hasil":          "#tabel-harga > tbody > tr",
    "no_data_message":      "td.dataTables_empty",
}
```

3. **Tambahkan health check endpoint** `GET /api/health-check` yang menjalankan navigasi sederhana ke portal BI dan memverifikasi keberadaan elemen kunci, tanpa melakukan scraping penuh.

#### Skenario E5 — Data Kosong vs. Error Sistem

Penting untuk **membedakan antara data kosong (kondisi valid) dan kegagalan sistem**.
- **Data kosong** = Portal BI berhasil diakses dan form berhasil diisi, namun tidak ada rekaman harga untuk kombinasi filter yang dipilih. Ini **bukan error**; kembalikan respons informatif (bukan HTTP 5xx).
- **Kegagalan sistem** = Playwright gagal berinteraksi dengan portal BI karena masalah teknis.

Frontend harus menampilkan pesan yang berbeda: "Tidak ada data untuk filter ini — coba ubah tanggal atau parameter lain" vs. "Terjadi kesalahan teknis".

#### Skenario E9 — Deteksi Bot oleh Portal BI

Portal BI mungkin memiliki mekanisme anti-bot. Langkah mitigasi:
- Konfigurasi `user_agent` yang realistis (sudah dilakukan).
- Tambahkan jeda antar aksi (sudah dilakukan dengan `wait_for_timeout`).
- Jangan jalankan scraping dengan frekuensi sangat tinggi dalam waktu singkat.
- Jika terblokir, implementasikan **exponential backoff retry** (coba ulang 1x setelah jeda 5 detik, sebelum menyerah dan mengembalikan error).

---

## 8. Rekomendasi Tech Stack & Arsitektur

### 8.1 Stack yang Direkomendasikan

| Layer | Teknologi | Alasan Pemilihan |
|---|---|---|
| **Frontend** | HTML5 + Vanilla JavaScript (ES6+) + CSS3 | Zero dependency, cepat dimuat, mudah di-maintain, tidak perlu build step/bundler |
| **Backend Framework** | Python 3.11+ + **FastAPI** | Async-native (cocok untuk Playwright async), auto-dokumentasi API (Swagger UI), validasi input bawaan via Pydantic, performa tinggi |
| **Web Scraping Engine** | **Playwright** (library `playwright` untuk Python) | Lebih andal daripada Selenium untuk halaman modern berbasis JavaScript; mendukung async; mode headless yang matang; auto-wait bawaan |
| **Browser** | Chromium (via Playwright) | Dikelola otomatis oleh Playwright; tidak perlu install ChromeDriver terpisah |
| **Server** | **Uvicorn** (ASGI server) | Performa tinggi untuk FastAPI; production-ready |
| **Deployment** | Docker + Docker Compose | Reprodusibilitas lingkungan; Playwright berjalan konsisten di dalam container |

### 8.2 Diagram Arsitektur Sistem

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT (Browser)                        │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              SPA: index.html (HTML + JS + CSS)           │   │
│  │                                                         │   │
│  │  [Form Input] → [Submit Button] → [Status Display]      │   │
│  │                      │                    ▲             │   │
│  └──────────────────────┼────────────────────┼─────────────┘   │
│                         │ HTTP POST          │ CSV / JSON       │
└─────────────────────────┼────────────────────┼─────────────────┘
                          │                    │
                          ▼                    │
┌─────────────────────────────────────────────────────────────────┐
│                        SERVER (Docker)                          │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   FastAPI + Uvicorn                      │   │
│  │                                                         │   │
│  │  POST /api/scrape                                       │   │
│  │       │                                                 │   │
│  │       ▼                                                 │   │
│  │  [Pydantic Validation] → [Semaphore Check]              │   │
│  │                                   │                     │   │
│  │                                   ▼                     │   │
│  │  ┌────────────────────────────────────────────────┐    │   │
│  │  │         Playwright (Async, Headless)            │    │   │
│  │  │                                                │    │   │
│  │  │  Chromium → bi.go.id/hargapangan               │    │   │
│  │  │  → Fill Form → Click Search → Wait Table       │    │   │
│  │  │  → Extract Data → Close Browser                │    │   │
│  │  └────────────────────────────────────────────────┘    │   │
│  │                    │                                    │   │
│  │                    ▼                                    │   │
│  │         [Convert to CSV] → [Return Response]            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                          │
                          ▼ (Outbound HTTPS)
┌─────────────────────────────────────────────────────────────────┐
│              Portal Target: bi.go.id/hargapangan                │
└─────────────────────────────────────────────────────────────────┘
```

### 8.3 Alternatif yang Dipertimbangkan dan Ditolak

| Alternatif | Alasan Ditolak |
|---|---|
| **Selenium** | Lebih lambat dari Playwright; memerlukan manajemen ChromeDriver terpisah; kurang handal untuk SPA modern |
| **BeautifulSoup + requests** | Tidak dapat menjalankan JavaScript; portal BI merender tabel via AJAX, sehingga HTML statis tidak mengandung data |
| **Streamlit (Frontend)** | Terlalu "opinionated" untuk UI kustom; overhead library besar; tidak memberikan kontrol CSS penuh untuk antarmuka yang bersih |
| **Flask (Backend)** | Sinkronus secara default; memerlukan konfigurasi tambahan untuk async Playwright; FastAPI lebih modern dan efisien |
| **Scrapy** | Overhead terlalu besar untuk use case single-target ini; tidak mendukung JavaScript rendering secara native |

---

## 9. Struktur Proyek & Panduan Implementasi

### 9.1 Struktur Direktori Proyek

```
bi-harga-scraper/
├── backend/
│   ├── main.py              # FastAPI app, endpoints
│   ├── scraper.py           # Logika Playwright (fungsi utama)
│   ├── selectors.py         # Semua CSS selector (mudah diperbarui)
│   ├── models.py            # Pydantic models (ScrapeRequest, dll.)
│   ├── exceptions.py        # Custom exception classes
│   ├── csv_converter.py     # Logika konversi data ke CSV
│   ├── kabupaten_data.py    # Mapping Provinsi → Kabupaten/Kota
│   └── requirements.txt     # Dependensi Python
│
├── frontend/
│   ├── index.html           # SPA utama (HTML + CSS + JS inline)
│   └── kabupaten_data.js    # (Opsional) Data kabupaten untuk frontend
│
├── logs/                    # Screenshot error Playwright (auto-created)
│
├── Dockerfile               # Container image definition
├── docker-compose.yml       # Orkestrasi container
└── README.md                # Panduan instalasi dan penggunaan
```

### 9.2 Dependensi Backend (`requirements.txt`)

```
fastapi==0.111.0
uvicorn[standard]==0.30.1
playwright==1.45.0
pydantic==2.7.4
python-multipart==0.0.9
```

### 9.3 Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies untuk Playwright/Chromium
RUN apt-get update && apt-get install -y \
    wget gnupg ca-certificates \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright dan browser Chromium
RUN playwright install chromium --with-deps

COPY backend/ ./backend/
COPY frontend/ ./frontend/

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 9.4 docker-compose.yml

```yaml
version: '3.8'
services:
  scraper:
    build: .
    ports:
      - "8000:8000"
    environment:
      - PLAYWRIGHT_NAVIGATION_TIMEOUT=30000
      - PLAYWRIGHT_SELECTOR_TIMEOUT=60000
      - MAX_CONCURRENT_SCRAPERS=3
    volumes:
      - ./logs:/app/logs  # Mount direktori log untuk debugging
    restart: unless-stopped
```

### 9.5 Langkah Instalasi & Menjalankan Aplikasi

```bash
# 1. Clone repositori
git clone <repo-url>
cd bi-harga-scraper

# 2. Jalankan dengan Docker Compose
docker-compose up --build

# 3. Buka browser, akses aplikasi
open http://localhost:8000

# Alternatif — Menjalankan tanpa Docker (development)
# Pastikan Anda berada di root direktori proyek (bi-harga-scraper)
pip install -r backend/requirements.txt
playwright install chromium
uvicorn backend.main:app --reload --port 8000
```

---

## 10. Definisi "Done" (Acceptance Criteria)

Sebuah fitur atau deliverable dianggap selesai apabila memenuhi **seluruh** kriteria berikut:

### 10.1 Fungsionalitas Inti

- [ ] Halaman web dapat dibuka di browser modern (Chrome, Firefox, Edge) terbaru.
- [ ] Semua 7 dropdown dan 1 date picker ter-render dengan opsi yang benar.
- [ ] Dropdown Kabupaten/Kota berubah secara dinamis saat Provinsi diubah.
- [ ] Tombol submit di-disable saat proses scraping berjalan.
- [ ] Indikator loading tampil saat proses scraping berjalan.
- [ ] Setelah scraping sukses, tombol "Download CSV" muncul.
- [ ] File CSV dapat diunduh dengan konten yang benar dan dapat dibuka di Microsoft Excel tanpa karakter rusak.

### 10.2 Kehandalan & Error Handling

- [ ] Aplikasi menampilkan pesan error yang jelas (bukan halaman error generik) ketika portal BI tidak dapat diakses.
- [ ] Aplikasi membedakan antara "data kosong" dan "error sistem" dengan pesan yang berbeda.
- [ ] Aplikasi dapat menangani timeout Playwright dengan graceful (tidak hang selamanya).
- [ ] Tombol submit dapat diklik kembali setelah proses gagal.

### 10.3 Kualitas Data

- [ ] Data yang ada di file CSV identik dengan data yang ditampilkan di tabel portal BI untuk parameter yang sama.
- [ ] Semua kolom tabel dari portal BI terekstrak (tidak ada kolom yang terlewat).
- [ ] File CSV menggunakan karakter pemisah koma (`,`) dan dapat diparse dengan benar.

### 10.4 Performa

- [ ] Proses scraping (dari klik submit hingga file siap diunduh) selesai dalam ≤ 60 detik untuk kondisi jaringan normal.
- [ ] Aplikasi tidak crash atau hang apabila 3 pengguna menggunakannya secara bersamaan.

---

*Dokumen ini adalah versi 1.0.0. Seluruh perubahan pada spesifikasi harus didokumentasikan dalam versi baru dan disetujui oleh Product Manager sebelum diimplementasikan.*
