"""Mengunduh dataset Metro Interstate Traffic Volume dari UCI.

Jalankan: python src/download_data.py
Jika unduhan gagal, unduh manual dari
https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume
lalu letakkan file CSV (atau .csv.gz) di folder data/raw/.
"""
import io
import zipfile

import requests

from config import DATA_URL, RAW_DIR


def main():
    existing = list(RAW_DIR.glob("*.csv")) + list(RAW_DIR.glob("*.csv.gz"))
    if existing:
        print(f"Dataset sudah ada: {existing[0].name}")
        return

    print("Mengunduh dataset dari UCI ...")
    resp = requests.get(DATA_URL, timeout=60)
    resp.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        for name in zf.namelist():
            if name.endswith((".csv", ".csv.gz")):
                target = RAW_DIR / name.split("/")[-1]
                target.write_bytes(zf.read(name))
                print(f"Tersimpan: {target}")


if __name__ == "__main__":
    main()
