"""Demo interaktif prediksi volume lalu lintas.

Jalankan: streamlit run app.py
"""
import json
import sys
from datetime import date, time, datetime
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).parent / "src"))
import joblib  # noqa: E402
from config import IMAGE_DIR, META_FILE, MODEL_FILE  # noqa: E402
from features import WEATHER_CATEGORIES  # noqa: E402
from predict import kategori, predict  # noqa: E402

st.set_page_config(page_title="Prediksi Lalu Lintas", page_icon="🚦", layout="centered")
st.title("🚦 Prediksi Volume Lalu Lintas Berbasis AI")
st.caption("Inovasi transportasi: memperkirakan kepadatan jalan per jam dari waktu dan cuaca.")

if not MODEL_FILE.exists():
    st.error("Model belum dilatih. Jalankan `python src/train.py` terlebih dahulu.")
    st.stop()


@st.cache_resource
def load_model():
    return joblib.load(MODEL_FILE)


model = load_model()
info = json.loads(META_FILE.read_text()) if META_FILE.exists() else {}

col1, col2 = st.columns(2)
with col1:
    tgl = st.date_input("Tanggal", value=date.today())
    jam = st.slider("Jam", 0, 23, 8)
    libur = st.checkbox("Hari libur nasional")
with col2:
    cuaca = st.selectbox("Kondisi cuaca", WEATHER_CATEGORIES)
    suhu = st.slider("Suhu (°C)", -30, 40, 20)
    hujan = st.number_input("Curah hujan (mm/jam)", 0.0, 100.0, 0.0, step=0.5)
    awan = st.slider("Tutupan awan (%)", 0, 100, 20)

waktu = datetime.combine(tgl, time(jam))
if st.button("Prediksi", type="primary", use_container_width=True):
    v = predict(model, date_time=waktu, temp_c=suhu, weather_main=cuaca,
                rain_1h=hujan, clouds_all=awan, is_holiday=int(libur))
    st.metric("Perkiraan volume", f"{v:,.0f} kendaraan/jam", kategori(v))

    # Prediksi sepanjang hari yang sama
    rows = [predict(model, date_time=datetime.combine(tgl, time(h)), temp_c=suhu,
                    weather_main=cuaca, rain_1h=hujan, clouds_all=awan,
                    is_holiday=int(libur)) for h in range(24)]
    st.subheader("Perkiraan sepanjang hari")
    st.line_chart(pd.DataFrame({"Volume": rows}, index=range(24)))

with st.expander("Tentang model"):
    if info:
        st.write(f"Model: **{info['model']}**")
        st.json(info.get("metrik_uji", {}))
    img = IMAGE_DIR / "perbandingan_model.png"
    if img.exists():
        st.image(str(img))
