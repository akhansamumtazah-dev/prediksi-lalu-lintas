# 🚦 Prediksi Volume Lalu Lintas Berbasis AI
🔗 **Aplikasi online:** https://prediksi-lalu-lintas-hnhw2coamsspruhvf3mmyt.streamlit.app/

**Team-Based Project UAS — Pengantar AI (Kecerdasan Buatan)**
Tema: *Inovasi Transportasi Berbasis AI*

## Latar Belakang

Kemacetan lalu lintas menimbulkan kerugian waktu, pemborosan bahan bakar, dan polusi udara. Salah satu inovasi transportasi berbasis AI adalah **memprediksi kepadatan lalu lintas sebelum terjadi**. Dengan prediksi ini, pengelola jalan dapat mengatur lampu lalu lintas secara adaptif, aplikasi navigasi dapat menyarankan rute dan jam berangkat yang lebih baik, dan operator transportasi umum dapat menambah armada pada jam sibuk.

Proyek ini membangun model *machine learning* yang memprediksi **volume kendaraan per jam** berdasarkan waktu (jam, hari, bulan, hari libur) dan kondisi cuaca.

## Tujuan

1. Membersihkan dan menyiapkan data lalu lintas historis.
2. Menganalisis pola lalu lintas berdasarkan waktu dan cuaca.
3. Membandingkan beberapa model *machine learning* untuk prediksi volume lalu lintas.
4. Menyediakan model akhir yang dapat dijalankan melalui terminal dan aplikasi web sederhana.

## Dataset

**Metro Interstate Traffic Volume** — [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume)

Data berisi volume lalu lintas per jam di jalan tol I-94 (Minneapolis–St Paul, AS) tahun 2012–2018, sekitar 48 ribu baris.

| Kolom | Keterangan |
|---|---|
| `holiday` | Nama hari libur nasional |
| `temp` | Suhu rata-rata (Kelvin) |
| `rain_1h`, `snow_1h` | Curah hujan / salju dalam 1 jam (mm) |
| `clouds_all` | Tutupan awan (%) |
| `weather_main` | Kategori cuaca utama |
| `date_time` | Tanggal dan jam pencatatan |
| `traffic_volume` | **Target**: jumlah kendaraan per jam |

## Alur Kerja

```
Unduh data → Pembersihan data → Feature engineering → EDA
          → Latih 3 model → Evaluasi (MAE, RMSE, R²) → Simpan model terbaik
          → Prediksi (terminal / aplikasi Streamlit)
```

## Struktur Repositori

```
prediksi-lalu-lintas/
├── data/
│   ├── raw/              # data mentah (tidak di-commit)
│   └── processed/        # data bersih (tidak di-commit)
├── images/               # grafik hasil EDA & evaluasi
├── models/               # model terlatih
├── results/              # laporan pembersihan & tabel metrik
├── src/
│   ├── config.py         # konfigurasi path
│   ├── download_data.py  # unduh dataset
│   ├── preprocessing.py  # pembersihan data
│   ├── features.py       # feature engineering
│   ├── eda.py            # analisis data eksploratif
│   ├── train.py          # pelatihan & evaluasi model
│   └── predict.py        # prediksi dari terminal
├── app.py                # aplikasi demo Streamlit
├── requirements.txt
├── CONTRIBUTING.md
└── README.md
```

## Pembersihan Data

| Masalah | Penanganan |
|---|---|
| Satu jam tercatat lebih dari sekali (kondisi cuaca ganda) | Hapus duplikat, simpan satu baris per jam |
| Hari libur hanya ditandai pada jam 00:00 | Tandai seluruh jam pada tanggal libur (`is_holiday`) |
| Suhu bernilai 0 Kelvin (kesalahan sensor) | Hapus baris |
| Curah hujan ekstrem (> 100 mm/jam) | Hapus baris sebagai outlier |
| Suhu dalam Kelvin | Konversi ke Celsius (`temp_c`) |
| Missing value | Isi nilai cuaca/curah hujan default |

Detail jumlah baris yang dihapus ada di `results/laporan_pembersihan.txt`.

## Feature Engineering

- `hour`, `day_of_week`, `month` — diambil dari `date_time`
- `is_weekend` — Sabtu/Minggu
- `is_rush_hour` — jam 06–09 dan 15–18 pada hari kerja
- `is_holiday` — hari libur nasional
- `weather_main` — di-*one-hot encoding*

## Hasil EDA

| Pola per jam | Pola per hari |
|---|---|
| ![Pola per jam](images/pola_per_jam.png) | ![Pola per hari](images/pola_per_hari.png) |

![Pengaruh cuaca](images/pengaruh_cuaca.png)

**Temuan utama:** Lalu lintas paling padat pada jam berangkat dan pulang kerja di hari kerja, sedangkan akhir pekan lebih rendah dan merata.

## Pemodelan & Evaluasi

Data dibagi **berdasarkan waktu**: 80% data terlama untuk pelatihan dan 20% data terbaru untuk pengujian. Cara ini meniru kondisi nyata, yaitu memprediksi masa depan dari data masa lalu.

| Model | MAE | RMSE | R² |
|---|---|---|---|
| Linear Regression (baseline) | 1169,3 | 1374,0 | o,514 |
| Random Forest | 246,1 | 419,5 | 0,955 |
| Gradient Boosting | 236,6 | 396,7 | 0,959 |



![Prediksi vs aktual](images/prediksi_vs_aktual.png)
![Feature importance](images/feature_importance.png)

## Cara Menjalankan

```bash
# 1. Clone repositori
git clone https://github.com/<username>/prediksi-lalu-lintas.git
cd prediksi-lalu-lintas

# 2. Install dependensi
pip install -r requirements.txt

# 3. Unduh dan bersihkan data
python src/download_data.py
python src/preprocessing.py

# 4. Analisis data (grafik tersimpan di images/)
python src/eda.py

# 5. Latih dan evaluasi model
python src/train.py

# 6. Prediksi dari terminal
python src/predict.py --waktu "2026-12-14 08:00" --suhu 24 --cuaca Rain --hujan 2.5

# 7. Jalankan aplikasi web
streamlit run app.py
```

## Keterbatasan & Pengembangan

- Data berasal dari satu ruas jalan di Amerika Serikat, sehingga pola belum tentu sama dengan kota di Indonesia.
- Model belum memakai data historis jam sebelumnya (*lag features*) yang dapat meningkatkan akurasi.
- Pengembangan berikutnya: memakai data lalu lintas kota di Indonesia (misalnya dari Dinas Perhubungan atau data terbuka pemerintah daerah), menambahkan data kejadian khusus (acara, kecelakaan), dan mengintegrasikan prediksi dengan sistem lampu lalu lintas adaptif.

## Anggota Tim

| Nama | NIM | Tugas |
|---|---|---|
| Azighah Khansa M | 21108052610021 | Pembersihan data (`preprocessing.py`) |
| Alifah Syifaunisma | 21108052610009 | EDA & visualisasi (`eda.py`) |
| Citra Trisna Lestari | 21108052610032 | Pemodelan & evaluasi (`train.py`) |
| Azighah Khansa M | 21108052610021 | Aplikasi & prediksi (`predict.py`, `app.py`) |
| Azighah Khansa M | 21108052610021 | Dokumentasi (`README.md`) |
