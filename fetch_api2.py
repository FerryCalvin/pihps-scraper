import urllib.request
import urllib.parse
import json

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode('utf-8-sig'))

try:
    provinces_data = fetch_json("https://www.bi.go.id/hargapangan/WebSite/Home/GetProvinceAll")
    
    result = {}
    for prov in provinces_data.get('data', []):
        pid = prov.get('province_id')
        pname = prov.get('province_name')
        if pid == 0 or pname == 'Semua Provinsi':
            continue
            
        url = f"https://www.bi.go.id/hargapangan/WebSite/Home/GetRegencyAll?ref_prov_id={pid}"
        reg_data = fetch_json(url)
        
        regencies = []
        for reg in reg_data.get('data', []):
            rname = reg.get('regency_name')
            if rname and rname != 'Semua Kota' and rname != 'Pilih Kota':
                regencies.append(rname)
                
        result[pname] = regencies
        print(f"Fetched {pname}: {len(regencies)} regencies")
        
    js_content = "const KABUPATEN_DATA = " + json.dumps(result, indent=4, ensure_ascii=False) + ";\n"
    
    with open('frontend/kabupaten_data.js', 'w', encoding='utf-8') as f:
        f.write(js_content)
        
    print("Updated frontend/kabupaten_data.js successfully.")
except Exception as e:
    print("Error:", e)
