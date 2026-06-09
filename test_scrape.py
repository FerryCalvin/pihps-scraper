import asyncio
import sys
from datetime import datetime

# Adjust Python path to import backend modules
sys.path.append('d:/project101/pihps-scraper/backend')
from scraper import scrape_bi_harga_pangan
from models import ScrapeRequest

async def test():
    req = ScrapeRequest(
        komoditas="Beras",
        jenis_pasar="Pasar Tradisional",
        provinsi="Jawa Barat",
        kabupaten_kota="Kota Bandung",
        periode="Harian",
        jenis_info="Harga",
        tanggal=datetime.now().date()
    )
    
    try:
        data = await scrape_bi_harga_pangan(req)
        print("Scraping successful:")
        for row in data:
            print(row)
    except Exception as e:
        print("Scraping failed:", e)

asyncio.run(test())
