"""Memuat dan membersihkan data mentah.

Jalankan: python src/preprocessing.py
Output : data/processed/traffic_clean.csv dan results/laporan_pembersihan.txt
"""
import pandas as pd

from config import CLEAN_FILE, RAW_DIR, RESULT_DIR


def load_raw() -> pd.DataFrame:
    files = sorted(RAW_DIR.glob("*.csv")) + sorted(RAW_DIR.glob("*.csv.gz"))
    if not files:
        raise FileNotFoundError(
            "Dataset belum ada. Jalankan dulu: python src/download_data.py"
        )
    return pd.read_csv(files[0])


def clean(df: pd.DataFrame):
    log = [f"Jumlah baris awal: {len(df):,}"]

    # 1. Konversi waktu dan urutkan
    df["date_time"] = pd.to_datetime(df["date_time"])
    df = df.sort_values("date_time")

    # 2. Duplikat: satu jam bisa tercatat beberapa kali karena kondisi cuaca ganda.
    #    Kita simpan satu baris per jam.
    n = len(df)
    df = df.drop_duplicates(subset="date_time", keep="first")
    log.append(f"Duplikat waktu dihapus: {n - len(df):,}")

    # 3. Hari libur: di data asli hanya ditandai pada jam 00:00.
    #    Tandai seluruh jam pada tanggal libur tersebut.
    hol = df["holiday"].fillna("None").astype(str)
    hol_dates = set(df.loc[~hol.isin(["None", "nan", ""]), "date_time"].dt.date)
    df["is_holiday"] = df["date_time"].dt.date.isin(hol_dates).astype(int)
    log.append(f"Jumlah tanggal libur: {len(hol_dates)}")

    # 4. Outlier suhu: 0 Kelvin tidak mungkin terjadi (kesalahan sensor)
    n = len(df)
    df = df[df["temp"] > 200]
    log.append(f"Outlier suhu (0 K) dihapus: {n - len(df):,}")

    # 5. Outlier curah hujan: nilai ekstrem (> 100 mm/jam) dianggap tidak wajar
    n = len(df)
    df = df[df["rain_1h"] <= 100]
    log.append(f"Outlier curah hujan dihapus: {n - len(df):,}")

    # 6. Konversi suhu ke Celsius agar mudah dipahami
    df["temp_c"] = (df["temp"] - 273.15).round(2)

    # 7. Missing value
    df["weather_main"] = df["weather_main"].fillna("Clouds")
    for col in ["rain_1h", "snow_1h", "clouds_all"]:
        df[col] = df[col].fillna(0)
    df = df.dropna(subset=["traffic_volume"])

    cols = ["date_time", "is_holiday", "temp_c", "rain_1h", "snow_1h",
            "clouds_all", "weather_main", "traffic_volume"]
    df = df[cols].reset_index(drop=True)
    log.append(f"Jumlah baris akhir: {len(df):,}")
    return df, log


def main():
    df, log = clean(load_raw())
    df.to_csv(CLEAN_FILE, index=False)
    (RESULT_DIR / "laporan_pembersihan.txt").write_text("\n".join(log), encoding="utf-8")
    print("\n".join(log))
    print(f"Data bersih tersimpan di {CLEAN_FILE}")


if __name__ == "__main__":
    main()
