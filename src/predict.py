"""Prediksi volume lalu lintas dari terminal.

Contoh:
    python src/predict.py --waktu "2026-12-14 08:00" --suhu 24 --cuaca Rain --hujan 2.5
"""
import argparse

import joblib

from config import MODEL_FILE
from features import WEATHER_CATEGORIES, make_input


def predict(model, **kwargs) -> float:
    return max(0.0, float(model.predict(make_input(**kwargs))[0]))


def kategori(v: float) -> str:
    if v < 1500:
        return "Lancar"
    if v < 4000:
        return "Ramai lancar"
    if v < 5500:
        return "Padat"
    return "Sangat padat"


def main():
    p = argparse.ArgumentParser(description="Prediksi volume lalu lintas per jam")
    p.add_argument("--waktu", required=True, help='Format "YYYY-MM-DD HH:MM"')
    p.add_argument("--suhu", type=float, default=20.0, help="Suhu dalam °C")
    p.add_argument("--cuaca", default="Clear", choices=WEATHER_CATEGORIES)
    p.add_argument("--hujan", type=float, default=0.0, help="Curah hujan mm/jam")
    p.add_argument("--salju", type=float, default=0.0, help="Salju mm/jam")
    p.add_argument("--awan", type=int, default=0, help="Tutupan awan 0–100 persen")
    p.add_argument("--libur", action="store_true", help="Tandai jika hari libur")
    a = p.parse_args()

    if not MODEL_FILE.exists():
        raise SystemExit("Model belum ada. Jalankan dulu: python src/train.py")
    model = joblib.load(MODEL_FILE)

    v = predict(model, date_time=a.waktu, temp_c=a.suhu, weather_main=a.cuaca,
                rain_1h=a.hujan, snow_1h=a.salju, clouds_all=a.awan,
                is_holiday=int(a.libur))
    print(f"Prediksi volume lalu lintas: {v:,.0f} kendaraan/jam ({kategori(v)})")


if __name__ == "__main__":
    main()
