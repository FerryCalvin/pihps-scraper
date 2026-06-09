import asyncio
from playwright.async_api import async_playwright

async def get_html():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto('https://www.bi.go.id/hargapangan', wait_until='networkidle')
        
        # Opsi: Tunggu sedikit supaya JS render
        await page.wait_for_timeout(5000)

        html = await page.content()
        with open('hargapangan.html', 'w', encoding='utf-8') as f:
            f.write(html)
            
        await browser.close()

asyncio.run(get_html())
