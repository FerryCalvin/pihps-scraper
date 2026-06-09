import sys
import os

# Ensure backend directory is in sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

import asyncio
import time
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from models import ScrapeRequest
from scraper import scrape_bi_harga_pangan
from csv_converter import convert_to_csv
from exceptions import ScrapingTimeoutException, EmptyDataException, SelectorNotFoundException, ScrapingException

# Setup logger
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s'
)
logger = logging.getLogger("pihps-scraper")

# Global semaphore variable to be initialized inside lifespan
SCRAPING_SEMAPHORE = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global SCRAPING_SEMAPHORE
    max_concurrent = int(os.getenv("MAX_CONCURRENT_SCRAPERS", 3))
    SCRAPING_SEMAPHORE = asyncio.Semaphore(max_concurrent)
    logger.info(f"Initialized scraping semaphore with limit: {max_concurrent}")
    try:
        yield
    except asyncio.CancelledError:
        pass

app = FastAPI(title="BI Harga Pangan Scraper", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

@app.post("/api/scrape")
async def scrape_endpoint(request: ScrapeRequest):
    start_time = time.time()
    params_dict = request.model_dump()
    logger.info(f"Received scraping request: params={params_dict}")

    # E8: Check if semaphore is locked (all permits acquired)
    if SCRAPING_SEMAPHORE is not None and SCRAPING_SEMAPHORE._value == 0:
        duration = (time.time() - start_time) * 1000
        logger.warning(f"Request rejected: SERVER_BUSY (Duration: {duration:.2f}ms)")
        return JSONResponse(
            status_code=503,
            content={
                "error_code": "SERVER_BUSY",
                "detail": "Server sedang melayani permintaan scraping lain. Batas maksimum antrean tercapai.",
                "suggestion": "Silakan tunggu beberapa saat lalu coba lagi."
            }
        )

    try:
        async with SCRAPING_SEMAPHORE:
            data = await scrape_bi_harga_pangan(request)

        # Konversi ke CSV
        csv_content = convert_to_csv(data, request)

        duration = (time.time() - start_time) * 1000
        logger.info(f"Request succeeded: status=200 OK (Duration: {duration:.2f}ms)")

        # Kembalikan sebagai plain text CSV
        return PlainTextResponse(
            content=csv_content,
            status_code=200,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=hargapangan_{request.komoditas}_{request.tanggal}.csv"
            }
        )

    except ScrapingTimeoutException as e:
        duration = (time.time() - start_time) * 1000
        logger.error(f"Request failed: TARGET_TIMEOUT (Duration: {duration:.2f}ms)")
        return JSONResponse(
            status_code=408,
            content={
                "error_code": "TARGET_TIMEOUT",
                "detail": "Website Bank Indonesia tidak merespons dalam batas waktu yang ditentukan.",
                "suggestion": "Coba kembali beberapa menit kemudian."
            }
        )
    except EmptyDataException as e:
        duration = (time.time() - start_time) * 1000
        logger.info(f"Request completed: EMPTY_DATA (Duration: {duration:.2f}ms)")
        return JSONResponse(
            status_code=200,
            content={
                "error_code": "EMPTY_DATA",
                "detail": str(e),
                "suggestion": "Coba ubah parameter filter atau pilih tanggal yang berbeda."
            }
        )
    except SelectorNotFoundException as e:
        duration = (time.time() - start_time) * 1000
        logger.error(f"Request failed: DOM_CHANGED (Duration: {duration:.2f}ms)")
        return JSONResponse(
            status_code=503,
            content={
                "error_code": "DOM_CHANGED",
                "detail": str(e),
                "suggestion": "Hubungi administrator untuk memperbarui selector Playwright."
            }
        )
    except ScrapingException as e:
        duration = (time.time() - start_time) * 1000
        logger.error(f"Request failed: SCRAPING_ERROR (Duration: {duration:.2f}ms) | {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "error_code": "SCRAPING_ERROR",
                "detail": str(e),
                "suggestion": "Coba kembali. Jika masalah berlanjut, hubungi administrator."
            }
        )

# Sajikan file frontend statis
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
