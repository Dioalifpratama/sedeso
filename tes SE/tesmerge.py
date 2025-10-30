import requests
import json
import warnings
import os

warnings.filterwarnings('ignore', message='Unverified HTTPS request')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7,ms;q=0.6',
    'Origin': 'https://pelindung.bandung.go.id',
    'Referer': 'https://pelindung.bandung.go.id/',
}

API_URL = 'https://pelindung.bandung.go.id:8443/api/cek'
OUTPUT_DIR = 'cctv_data'
OUTPUT_FILE = 'cctv_bandung.json'

def fetch_cctv_data():
    """
    Mengambil data CCTV dari API dan menyimpannya ke file JSON.
    """
    try:
        print("Mengirim permintaan ke API...")
        response = requests.get(API_URL, headers=HEADERS, verify=False, timeout=20)
        
        response.raise_for_status()
        
        cctv_list = response.json()
        
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        file_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(cctv_list, f, ensure_ascii=False, indent=4)
        
        print("\nData berhasil diambil dan disimpan.")
        print(f"Jumlah data CCTV: {len(cctv_list)}")
        print(f"File disimpan di: {file_path}")
        
    except requests.exceptions.RequestException as e:
        print(f"Terjadi kesalahan saat meminta data dari API: {e}")
    except json.JSONDecodeError:
        print("Error: Respons dari API bukan JSON yang valid.")

if __name__ == "__main__":
    fetch_cctv_data()