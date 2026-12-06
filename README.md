# PIHPS Scraper — Bank Indonesia Food Price Data Extractor

A lightweight Single Page Application (SPA) and FastAPI backend for automating tabular food price extraction from `bi.go.id/hargapangan` using **Playwright** and exporting Excel-friendly CSV files.

![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

---

## Features

- **Minimalist Web UI**: Static HTML5/Vanilla JS interface replicating the PIHPS portal filters.
- **Headless Automation**: Navigates dropdowns, triggers AJAX queries, and parses result tables via Playwright.
- **Excel-Friendly CSV Export**: Outputs UTF-8 CSV with BOM (`csv_converter.py`) for clean spreadsheet imports.
- **Concurrency Guard**: Built-in backend semaphore prevents parallel Playwright overload.

## Project Structure

```text
pihps-scraper/
├── backend/
│   ├── main.py            # FastAPI entrypoint & CORS
│   ├── scraper.py         # Playwright automation logic
│   ├── dom_selectors.py   # Portal CSS selectors
│   ├── models.py          # Pydantic request schemas
│   ├── exceptions.py      # Custom exception classes
│   ├── csv_converter.py   # CSV builder
│   └── requirements.txt
├── frontend/
│   ├── index.html         # SPA UI
│   └── kabupaten_data.js  # Province-to-regency mapping
├── Dockerfile
├── docker-compose.yml
└── pihps.bat              # Windows startup helper
```

## Getting Started

### Local (Windows)
```powershell
.\pihps start
```
Open `http://localhost:8000`.

### Docker
```bash
docker-compose up --build -d
```
Open `http://localhost:8000`. Stop with `docker-compose down`.

> **Troubleshooting**: If the portal DOM changes, check `logs/` for automatic failure screenshots and update selectors in `backend/dom_selectors.py`.

## License

This project is licensed under the [MIT License](LICENSE).
