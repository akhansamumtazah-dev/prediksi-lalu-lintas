"""Konfigurasi path dan konstanta proyek."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "models"
IMAGE_DIR = ROOT / "images"
RESULT_DIR = ROOT / "results"

DATA_URL = "https://archive.ics.uci.edu/static/public/492/metro+interstate+traffic+volume.zip"
CLEAN_FILE = PROCESSED_DIR / "traffic_clean.csv"
MODEL_FILE = MODEL_DIR / "model_terbaik.joblib"
META_FILE = MODEL_DIR / "model_info.json"

RANDOM_STATE = 42
TEST_SIZE = 0.2  # 20% data paling akhir (berdasarkan waktu) untuk pengujian

for d in (RAW_DIR, PROCESSED_DIR, MODEL_DIR, IMAGE_DIR, RESULT_DIR):
    d.mkdir(parents=True, exist_ok=True)
