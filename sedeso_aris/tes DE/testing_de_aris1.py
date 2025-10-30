import pandas as pd
import requests
from sqlalchemy import create_engine
from sqlalchemy.types import DateTime

# Konfigurasi 
CSV_PATH = "sample-data-etl.csv"
DB_URI = "postgresql://postgres:rahasia2024@10.100.1.102:5432/citus"
TABLE_NAME = "training_de_aris" 

# fungsi mengambil city code dari api

def get_city_code(city_name):
    url = f"http://10.11.2.35:8939/v2/percolator/single/kemendagri/city/2024/1?query={city_name}&mode=code"
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return resp.text.strip()
    except Exception:
        pass
    return None


def load_data(csv_path: str) -> pd.DataFrame:
    print(f"[INFO] Membaca data dari {csv_path} ...")
    df = pd.read_csv(csv_path)

    if "created_at" not in df.columns or "city_name" not in df.columns:
        raise ValueError("File CSV harus memiliki kolom 'created_at' dan 'city_name'.")

    sample_value = str(df["created_at"].iloc[0])

    try:
        # jika datanya numerik epoch miliseconds
        if sample_value.isdigit():
            df["created_at"] = pd.to_datetime(df["created_at"], unit="ms")
            print("[INFO] Deteksi format epoch miliseconds - dikonversi ke datetime.")
        else:
            # jika sudah string datetime
            df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
            print("[INFO] Deteksi format string datetime - dikonversi langsung.")
    except Exception as e:
        print(f"[WARN] Gagal konversi created_at otomatis: {e}")
        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    # validasi hasil
    if df["created_at"].isna().any():
        print("[WARN] Ada nilai created_at yang gagal dikonversi menjadi datetime.")

    print(f"[INFO] Total baris data: {len(df)}")
    return df


def enrich_city_code(df: pd.DataFrame) -> pd.DataFrame:
    print("[INFO] Mengambil city_code dari API ...")
    df["city_code"] = df["city_name"].apply(get_city_code)
    return df


def save_to_db(df: pd.DataFrame, db_uri: str, table_name: str):
    print(f"[INFO] Menyimpan data ke database tabel '{table_name}' ...")
    try:
        engine = create_engine(db_uri)
        df.to_sql(
            table_name,
            engine,
            index=False,
            if_exists="append",
            chunksize=100,
            dtype={"created_at": DateTime()},
        )
        print("[SUCCESS] Data berhasil disimpan ke database.")
    except SQLAlchemyError as e:
        print(f"[ERROR] Gagal menyimpan ke database: {e}")


# main program
def main():
    print("=== ETL Process: training_de_aris ===")

    # load data dari csv
    df = load_data(CSV_PATH)

    # tambah kolom city_code dari api
    df = enrich_city_code(df)

    # tampilkan hasil untuk verifikasi
    print("\n[DEBUG] Contoh hasil data:")
    print(df.head())

    # simpan ke database
    save_to_db(df, DB_URI, TABLE_NAME)

    print("\n=== Proses selesai ===")


if __name__ == "__main__":
    main()