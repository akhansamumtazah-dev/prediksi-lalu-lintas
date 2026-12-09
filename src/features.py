"""Feature engineering: mengubah waktu dan cuaca menjadi fitur model."""
import pandas as pd

WEATHER_CATEGORIES = ["Clear", "Clouds", "Rain", "Drizzle", "Mist", "Haze",
                      "Fog", "Thunderstorm", "Snow", "Smoke", "Squall"]

NUMERIC_FEATURES = ["hour", "day_of_week", "month", "is_weekend", "is_rush_hour",
                    "is_holiday", "temp_c", "rain_1h", "snow_1h", "clouds_all"]
CATEGORICAL_FEATURES = ["weather_main"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET = "traffic_volume"


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    dt = pd.to_datetime(df["date_time"])
    df["hour"] = dt.dt.hour
    df["day_of_week"] = dt.dt.dayofweek          # 0 = Senin, 6 = Minggu
    df["month"] = dt.dt.month
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    # Jam sibuk: pagi 06–09 dan sore 15–18 pada hari kerja
    rush = df["hour"].between(6, 9) | df["hour"].between(15, 18)
    df["is_rush_hour"] = (rush & (df["is_weekend"] == 0)).astype(int)
    return df


def make_input(date_time, temp_c, weather_main, rain_1h=0.0, snow_1h=0.0,
               clouds_all=0, is_holiday=0) -> pd.DataFrame:
    """Membuat satu baris input untuk prediksi."""
    row = pd.DataFrame([{
        "date_time": pd.to_datetime(date_time), "is_holiday": int(is_holiday),
        "temp_c": temp_c, "rain_1h": rain_1h, "snow_1h": snow_1h,
        "clouds_all": clouds_all, "weather_main": weather_main,
    }])
    return add_features(row)[FEATURES]
