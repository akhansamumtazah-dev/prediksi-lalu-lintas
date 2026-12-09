"""Melatih dan membandingkan 3 model, lalu menyimpan model terbaik.

Jalankan: python src/train.py
"""
import json

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import preprocessing
from config import (CLEAN_FILE, IMAGE_DIR, META_FILE, MODEL_FILE, RANDOM_STATE,
                    RESULT_DIR, TEST_SIZE)
from features import (CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES, TARGET,
                      WEATHER_CATEGORIES, add_features)


def build_pipeline(model, scale=False):
    num = StandardScaler() if scale else "passthrough"
    pre = ColumnTransformer([
        ("num", num, NUMERIC_FEATURES),
        ("cat", OneHotEncoder(categories=[WEATHER_CATEGORIES], handle_unknown="ignore"),
         CATEGORICAL_FEATURES),
    ])
    return Pipeline([("pre", pre), ("model", model)])


def evaluate(y_true, y_pred):
    return {
        "MAE": mean_absolute_error(y_true, y_pred),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": r2_score(y_true, y_pred),
    }


def main():
    if not CLEAN_FILE.exists():
        preprocessing.main()
    df = add_features(pd.read_csv(CLEAN_FILE, parse_dates=["date_time"]))
    df = df.sort_values("date_time")

    # Pembagian berbasis waktu: data lama untuk latih, data terbaru untuk uji
    split = int(len(df) * (1 - TEST_SIZE))
    train, test = df.iloc[:split], df.iloc[split:]
    X_train, y_train = train[FEATURES], train[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]
    print(f"Data latih: {len(train):,} baris ({train.date_time.min():%Y-%m-%d} s.d. {train.date_time.max():%Y-%m-%d})")
    print(f"Data uji  : {len(test):,} baris ({test.date_time.min():%Y-%m-%d} s.d. {test.date_time.max():%Y-%m-%d})")

    models = {
        "Linear Regression": build_pipeline(LinearRegression(), scale=True),
        "Random Forest": build_pipeline(RandomForestRegressor(
            n_estimators=200, min_samples_leaf=3, n_jobs=-1, random_state=RANDOM_STATE)),
        "Gradient Boosting": build_pipeline(HistGradientBoostingRegressor(
            max_iter=400, learning_rate=0.05, random_state=RANDOM_STATE)),
    }

    results, preds = [], {}
    for name, pipe in models.items():
        pipe.fit(X_train, y_train)
        preds[name] = pipe.predict(X_test)
        m = evaluate(y_test, preds[name])
        results.append({"Model": name, **m})
        print(f"{name:18s} MAE={m['MAE']:.1f}  RMSE={m['RMSE']:.1f}  R2={m['R2']:.3f}")

    res = pd.DataFrame(results).sort_values("RMSE").round(3)
    res.to_csv(RESULT_DIR / "perbandingan_model.csv", index=False)
    best = res.iloc[0]["Model"]
    print(f"\nModel terbaik: {best}")

    joblib.dump(models[best], MODEL_FILE)
    META_FILE.write_text(json.dumps({
        "model": best, "fitur": FEATURES,
        "metrik_uji": res.iloc[0].drop("Model").to_dict(),
    }, indent=2), encoding="utf-8")
    print(f"Model tersimpan di {MODEL_FILE}")

    # Grafik prediksi vs aktual (2 minggu terakhir data uji)
    n = 24 * 14
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(test["date_time"].iloc[-n:], y_test.iloc[-n:], label="Aktual", lw=1.5)
    ax.plot(test["date_time"].iloc[-n:], preds[best][-n:], label=f"Prediksi ({best})", lw=1.2)
    ax.set(title="Prediksi vs Aktual (2 Minggu Terakhir)", ylabel="Kendaraan per jam")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "prediksi_vs_aktual.png", dpi=120)
    plt.close(fig)

    # Grafik perbandingan model
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.barh(res["Model"], res["RMSE"], color="#2b7bba")
    ax.set(title="Perbandingan RMSE (lebih kecil lebih baik)", xlabel="RMSE")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "perbandingan_model.png", dpi=120)
    plt.close(fig)

    # Feature importance dari Random Forest
    rf = models["Random Forest"]
    names = rf.named_steps["pre"].get_feature_names_out()
    names = [x.split("__", 1)[1] for x in names]
    imp = pd.Series(rf.named_steps["model"].feature_importances_, index=names)
    imp = imp.sort_values().tail(12)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(imp.index, imp.values, color="#59a14f")
    ax.set(title="Feature Importance (Random Forest)", xlabel="Kepentingan")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "feature_importance.png", dpi=120)
    plt.close(fig)
    imp.sort_values(ascending=False).round(4).to_csv(RESULT_DIR / "feature_importance.csv")
    print("Grafik evaluasi tersimpan di folder images/")


if __name__ == "__main__":
    main()
