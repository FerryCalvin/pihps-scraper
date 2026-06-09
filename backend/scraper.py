import asyncio
import os
import json
import urllib.request
import urllib.parse
import socket
from datetime import datetime

from models import ScrapeRequest
from exceptions import EmptyDataException, ScrapingException, ScrapingTimeoutException

def fetch_json(url: str) -> dict:
    """
    Mengambil data JSON dari URL target dengan header browser untuk menghindari blokir.
    """
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'X-Requested-With': 'XMLHttpRequest'
        }
    )
    try:
        # Menetapkan timeout 30 detik agar tidak hang selamanya
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8-sig'))
    except urllib.error.URLError as e:
        if isinstance(e.reason, socket.timeout):
            raise ScrapingTimeoutException("Waktu tunggu (timeout) menghubungi server Bank Indonesia habis.")
        raise ScrapingException(f"Gagal menghubungi server Bank Indonesia (URLError): {str(e.reason)}")
    except (socket.timeout, TimeoutError) as e:
        raise ScrapingTimeoutException("Waktu tunggu (timeout) menghubungi server Bank Indonesia habis.")
    except Exception as e:
        raise ScrapingException(f"Terjadi kesalahan saat mengambil data dari Bank Indonesia: {str(e)}")


async def fetch_json_async(url: str) -> dict:
    """
    Menjalankan fetch_json secara asynchronous menggunakan thread pool.
    """
    return await asyncio.to_thread(fetch_json, url)

def clean_name(name: str) -> str:
    """
    Membersihkan whitespace dan mengubah string menjadi lowercase untuk pencarian case-insensitive.
    """
    return name.strip().lower()

def clean_regency_name(name: str) -> str:
    """
    Membersihkan prefiks kota/kabupaten agar pencarian regency lebih fleksibel.
    """
    name = clean_name(name)
    for prefix in ["kota ", "kabupaten ", "kab. "]:
        if name.startswith(prefix):
            name = name[len(prefix):].strip()
    return name

def load_commodity_tree() -> list[dict]:
    """
    Membaca daftar komoditas dari file commodities_tree.json.
    """
    path = os.path.join(os.path.dirname(__file__), "commodities_tree.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f).get("data", [])
    except Exception as e:
        raise ScrapingException(f"Gagal membaca file commodities_tree.json: {str(e)}")

def find_commodity_id(komoditas: str, tree: list[dict]) -> tuple[str, str]:
    """
    Mencari ID komoditas berdasarkan nama menggunakan pencarian persis atau substring.
    Mengembalikan (TreeID, TreeName).
    """
    target = clean_name(komoditas)
    # 1. Pencarian persis
    for item in tree:
        if clean_name(item.get("TreeName", "")) == target:
            return item.get("TreeID"), item.get("TreeName")
    # 2. Pencarian substring
    for item in tree:
        tname = clean_name(item.get("TreeName", ""))
        if target in tname or tname in target:
            return item.get("TreeID"), item.get("TreeName")
    raise ScrapingException(f"Komoditas '{komoditas}' tidak ditemukan dalam daftar portal.")

def map_to_official_comcat_id(tree_id: str) -> str:
    """
    Memetakan local TreeID (misal "1" atau "1_1") ke format comcat_id BI API.
    Contoh:
    - "1" -> "cat_1"
    - "1_1" -> "com_1"
    """
    if "_" in tree_id:
        parts = tree_id.split("_")
        return f"com_{parts[1]}"
    else:
        return f"cat_{tree_id}"

def format_to_bi_date(dt) -> str:
    """
    Memformat datetime.date/datetime ke format tanggal locale Indonesia (e.g. "09 Jun 26").
    """
    months_id = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
        7: "Jul", 8: "Agt", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"
    }
    day_str = f"{dt.day:02d}"
    month_str = months_id[dt.month]
    year_str = f"{dt.year % 100:02d}"
    return f"{day_str} {month_str} {year_str}"

def format_homepage_price(nilai) -> str:
    """
    Memformat nilai harga dari homepage API menjadi format "Rp. X.XXX" khas Indonesia.
    """
    if nilai is None:
        return "-"
    try:
        val_float = float(nilai)
        if val_float == 0:
            return "-"
        if val_float.is_integer():
            formatted = f"{int(val_float):,}".replace(",", ".")
        else:
            parts = f"{val_float:.2f}".split('.')
            int_part = f"{int(parts[0]):,}".replace(",", ".")
            dec_part = parts[1]
            formatted = f"{int_part},{dec_part}"
        return f"Rp. {formatted}"
    except (ValueError, TypeError):
        return str(nilai)

def format_daerah_price(val_str: str) -> str:
    """
    Memformat string harga dari API daerah (GetGridDataDaerah) menjadi format "Rp. X.XXX" khas Indonesia.
    Ini mencegah Excel melakukan auto-format dan memotong angka nol di belakang (e.g. 14.650 menjadi 14.65).
    """
    if val_str is None or val_str == "" or val_str == "-":
        return "-"
    # Hapus koma ribuan dari API daerah untuk diformat ulang
    clean_val = val_str.replace(",", "")
    try:
        val_int = int(clean_val)
        formatted = f"{val_int:,}".replace(",", ".")
        return f"Rp. {formatted}"
    except ValueError:
        return f"Rp. {val_str.replace(',', '.')}"

async def scrape_bi_harga_pangan(params: ScrapeRequest) -> list[dict]:
    """
    Fungsi utama pengganti Playwright scraping. Mengakses langsung API JSON Bank Indonesia.
    """
    # 1. Resolusi ID Jenis Pasar (price_type_id / priceType)
    pt_target = clean_name(params.jenis_pasar)
    if "tradisional" in pt_target:
        price_type_id = 1
    elif "modern" in pt_target:
        price_type_id = 2
    elif "pedagang besar" in pt_target:
        price_type_id = 3
    elif "produsen" in pt_target:
        price_type_id = 4
    else:
        price_type_id = 1

    # 2. Resolusi ID Komoditas (TreeID / comcat_id)
    tree = load_commodity_tree()
    com_id, com_name = find_commodity_id(params.komoditas, tree)

    # 3. Format tanggal ke YYYY-MM-DD
    date_str = params.tanggal.strftime('%Y-%m-%d')

    # CASE A: Semua Provinsi (Menggunakan GetGridData1)
    if clean_name(params.provinsi) == "semua provinsi":
        # Resolusi parameter 'periode'
        p_target = clean_name(params.periode)
        if "day to day" in p_target or "harian" in p_target:
            periode_id = 1
        elif "week to week" in p_target or "mingguan" in p_target:
            periode_id = 2
        elif "month to month" in p_target or "bulanan" in p_target:
            periode_id = 3
        else:
            periode_id = 1

        # Resolusi parameter 'jenis'
        ji_target = clean_name(params.jenis_info)
        if "harga" == ji_target:
            jenis_id = 1
        elif "perubahan" in ji_target:
            jenis_id = 2
        elif "persentase" in ji_target:
            jenis_id = 3
        else:
            jenis_id = 1

        params_query = {
            'tanggal': date_str,
            'commodity': com_id,
            'priceType': price_type_id,
            'isPasokan': '0',
            'jenis': jenis_id,
            'periode': periode_id,
            'provId': '0'
        }
        query_string = urllib.parse.urlencode(params_query)
        url = f"https://www.bi.go.id/hargapangan/WebSite/Home/GetGridData1?{query_string}"
        
        res_data = await fetch_json_async(url)
        rows = res_data.get("data", [])
        if not rows:
            raise EmptyDataException(
                f"Tidak ada data untuk parameter yang dipilih (Komoditas: {params.komoditas}, Tanggal: {params.tanggal})."
            )
        
        # Validate that the response's Tanggal matches the requested date in Indonesian format.
        expected_date = format_to_bi_date(params.tanggal)
        first_row_tanggal = rows[0].get("Tanggal")
        if not first_row_tanggal or first_row_tanggal.strip() != expected_date:
            raise EmptyDataException(
                f"Tidak ada data untuk parameter yang dipilih (Komoditas: {params.komoditas}, Tanggal: {params.tanggal})."
            )

        result = []
        for r in rows:
            result.append({
                "Provinsi": r.get("Provinsi", ""),
                "Harga": format_homepage_price(r.get("Nilai"))
            })
        return result

    # CASE B: Provinsi Spesifik (Menggunakan GetGridDataDaerah)
    else:
        # Resolusi ID Provinsi
        prov_data = await fetch_json_async("https://www.bi.go.id/hargapangan/WebSite/Home/GetProvinceAll")
        provinces = prov_data.get("data", [])
        
        prov_target = clean_name(params.provinsi)
        prov_id = None
        # Cari persis
        for p in provinces:
            if clean_name(p.get("province_name", "")) == prov_target:
                prov_id = p.get("province_id")
                break
        # Cari substring
        if prov_id is None:
            for p in provinces:
                pname = clean_name(p.get("province_name", ""))
                if prov_target in pname or pname in prov_target:
                    prov_id = p.get("province_id")
                    break
        if prov_id is None:
            raise ScrapingException(f"Provinsi '{params.provinsi}' tidak ditemukan.")

        # Resolusi ID Kabupaten/Kota
        reg_id = ""
        if clean_regency_name(params.kabupaten_kota) not in ["semua kabupaten/kota", "semua kota", ""]:
            reg_data = await fetch_json_async(f"https://www.bi.go.id/hargapangan/WebSite/Home/GetRegencyAll?ref_prov_id={prov_id}")
            regencies = reg_data.get("data", [])
            reg_target = clean_regency_name(params.kabupaten_kota)
            
            # Coba cari berdasarkan indeks jika ada
            if params.kabupaten_kota_index is not None and params.kabupaten_kota_index > 0:
                for api_index in [params.kabupaten_kota_index, params.kabupaten_kota_index - 1]:
                    if 0 <= api_index < len(regencies):
                        candidate = regencies[api_index]
                        if clean_regency_name(candidate.get("regency_name", "")) == reg_target:
                            reg_id = str(candidate.get("regency_id"))
                            break

            # Fallback ke pencarian teks jika ID belum ditemukan
            if not reg_id:
                # Cari persis
                for r in regencies:
                    rname = clean_regency_name(r.get("regency_name", ""))
                    if rname == reg_target:
                        reg_id = str(r.get("regency_id"))
                        break

            
            # Cari substring
            if not reg_id:
                for r in regencies:
                    rname = clean_regency_name(r.get("regency_name", ""))
                    if reg_target in rname or rname in reg_target:
                        reg_id = str(r.get("regency_id"))
                        break
            if not reg_id:
                raise ScrapingException(f"Kabupaten/Kota '{params.kabupaten_kota}' tidak ditemukan.")


        # Resolusi parameter 'periode' (tipe_laporan)
        p_target = clean_name(params.periode)
        if "day to day" in p_target or "harian" in p_target:
            tipe_laporan = 1
        elif "week to week" in p_target or "mingguan" in p_target:
            tipe_laporan = 4
        elif "month to month" in p_target or "bulanan" in p_target:
            tipe_laporan = 5
        else:
            tipe_laporan = 1

        official_com_id = map_to_official_comcat_id(com_id)
        params_query = {
            'price_type_id': price_type_id,
            'comcat_id': official_com_id,
            'province_id': prov_id,
            'regency_id': reg_id,
            'market_id': '',
            'tipe_laporan': tipe_laporan,
            'start_date': date_str,
            'end_date': date_str
        }
        query_string = urllib.parse.urlencode(params_query)
        url = f"https://www.bi.go.id/hargapangan/WebSite/TabelHarga/GetGridDataDaerah?{query_string}"
        
        res_data = await fetch_json_async(url)
        rows = res_data.get("data", [])
        if not rows:
            raise EmptyDataException(
                f"Tidak ada data untuk parameter yang dipilih (Komoditas: {params.komoditas}, Tanggal: {params.tanggal})."
            )
        
        expected_date_key = params.tanggal.strftime('%d/%m/%Y')
        first_row = rows[0]
        if expected_date_key not in first_row:
            raise EmptyDataException(
                f"Tidak ada data untuk parameter yang dipilih (Komoditas: {params.komoditas}, Tanggal: {params.tanggal})."
            )

        is_child = "_" in com_id
        result = []
        for r in rows:
            if is_child and clean_name(r.get("name", "")) != clean_name(com_name):
                continue
            row_dict = {
                "No.": r.get("no", ""),
                "Komoditas (Rp)": r.get("name", "")
            }
            # Ambil semua kolom tanggal dinamis dan format nilainya
            for key, val in r.items():
                if key not in ["no", "name", "level", "id", "nomor"]:
                    row_dict[key] = format_daerah_price(val)
            result.append(row_dict)

        if not result:
            raise EmptyDataException(
                f"Tidak ada data untuk parameter yang dipilih (Komoditas: {params.komoditas}, Tanggal: {params.tanggal})."
            )
        return result
