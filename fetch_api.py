import urllib.request
import json

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode())

try:
    provinces = fetch_json("https://www.bi.go.id/hargapangan/WebSite/Home/GetProvinceAll")
    print(f"Provinces: {len(provinces['data'])} found")
    
    # Check if GetRegencyAll takes a province_id or if it returns all
    regencies = fetch_json("https://www.bi.go.id/hargapangan/WebSite/Home/GetRegencyAll")
    print(f"Regencies: {len(regencies['data'])} found")
    
    with open('locations.json', 'w') as f:
        json.dump({'provinces': provinces, 'regencies': regencies}, f, indent=4)
        
except Exception as e:
    print(e)
