import asyncio
import json
from playwright.async_api import async_playwright

async def get_locations():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto('https://www.bi.go.id/hargapangan', wait_until='networkidle')

        # Wait for the province dropdown
        await page.wait_for_selector("select[name='provinsi']")
        
        # Get all province options (excluding the default empty one if any)
        provinces = await page.eval_on_selector_all(
            "select[name='provinsi'] option",
            'options => options.map(o => ({ value: o.value, text: o.textContent.trim() })).filter(o => o.value !== "" && !o.text.toLowerCase().includes("semua provinsi"))'
        )
        
        result = {}
        for prov in provinces:
            await page.select_option("select[name='provinsi']", value=prov['value'])
            
            # Wait for kabupaten dropdown to update
            # Since the application uses: wait_for_selector('select[name="kabupaten"]:not([disabled])')
            # Let's do that and also wait a little bit to ensure options are loaded.
            try:
                await page.wait_for_selector("select[name='kabupaten']:not([disabled])", timeout=5000)
                await page.wait_for_timeout(1000) # Give it 1s extra to populate the options
                kabupatens = await page.eval_on_selector_all(
                    "select[name='kabupaten'] option",
                    'options => options.map(o => o.textContent.trim()).filter(text => text !== "Semua Kabupaten/Kota" && text !== "" && text !== "Pilih Kabupaten/Kota")'
                )
                result[prov['text']] = kabupatens
                print(f"Fetched {prov['text']}: {len(kabupatens)} kabupatens")
            except Exception as e:
                print(f"Error fetching for {prov['text']}: {e}")
            
        with open('kabupaten_data_fetched.json', 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            
        await browser.close()

asyncio.run(get_locations())
