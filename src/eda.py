"""Exploratory Data Analysis. Grafik disimpan ke folder images/.

Jalankan: python src/eda.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import CLEAN_FILE, IMAGE_DIR
from features import add_features

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / name, dpi=120)
    plt.close(fig)
    print(f"Tersimpan: images/{name}")


def main():
    df = add_features(pd.read_csv(CLEAN_FILE, parse_dates=["date_time"]))
    print(df.describe().round(2))

    # 1. Distribusi volume lalu lintas
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(df["traffic_volume"], bins=50, color="#2b7bba")
    ax.set(title="Distribusi Volume Lalu Lintas", xlabel="Kendaraan per jam", ylabel="Frekuensi")
    save(fig, "distribusi_volume.png")

    # 2. Pola per jam: hari kerja vs akhir pekan
    fig, ax = plt.subplots(figsize=(8, 4))
    for wk, label in [(0, "Hari kerja"), (1, "Akhir pekan")]:
        s = df[df["is_weekend"] == wk].groupby("hour")["traffic_volume"].mean()
        ax.plot(s.index, s.values, marker="o", label=label)
    ax.set(title="Rata-rata Volume per Jam", xlabel="Jam", ylabel="Kendaraan per jam")
    ax.set_xticks(range(0, 24, 2))
    ax.legend()
    save(fig, "pola_per_jam.png")

    # 3. Pola per hari
    fig, ax = plt.subplots(figsize=(8, 4))
    s = df.groupby("day_of_week")["traffic_volume"].mean()
    ax.bar([HARI[i] for i in s.index], s.values, color="#2b7bba")
    ax.set(title="Rata-rata Volume per Hari", ylabel="Kendaraan per jam")
    save(fig, "pola_per_hari.png")

    # 4. Pengaruh cuaca
    fig, ax = plt.subplots(figsize=(8, 4))
    s = df.groupby("weather_main")["traffic_volume"].mean().sort_values()
    ax.barh(s.index, s.values, color="#f28e2b")
    ax.set(title="Rata-rata Volume Berdasarkan Cuaca", xlabel="Kendaraan per jam")
    save(fig, "pengaruh_cuaca.png")


if __name__ == "__main__":
    main()
