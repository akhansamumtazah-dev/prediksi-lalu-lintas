# Panduan Kolaborasi Tim

## Pembagian Branch

Setiap anggota bekerja di branch masing-masing, jangan langsung di `main`.

| Branch | Isi pekerjaan |
|---|---|
| `feature/data-cleaning` | `src/download_data.py`, `src/preprocessing.py` |
| `feature/eda` | `src/eda.py`, grafik di `images/` |
| `feature/modeling` | `src/features.py`, `src/train.py` |
| `feature/streamlit-app` | `src/predict.py`, `app.py` |
| `docs/readme` | `README.md` |

## Langkah Kerja

```bash
# Ambil versi terbaru
git checkout main
git pull origin main

# Buat branch baru
git checkout -b feature/eda

# Setelah mengubah file
git add .
git commit -m "feat: tambah grafik pola lalu lintas per jam"
git push origin feature/eda
```

Lalu buka GitHub, klik **Compare & pull request**, tulis deskripsi perubahan, dan minta minimal satu anggota lain untuk review sebelum **Merge**.

## Format Pesan Commit

- `feat:` fitur baru — `feat: tambah fitur jam sibuk`
- `fix:` perbaikan — `fix: hapus outlier suhu 0 Kelvin`
- `docs:` dokumentasi — `docs: tambah hasil evaluasi di README`
- `refactor:` merapikan kode tanpa mengubah fungsi
- `chore:` hal teknis lain — `chore: update requirements.txt`

## Aturan

1. Jangan commit file data mentah (`data/raw/`) karena ukurannya besar.
2. Pastikan kode bisa dijalankan sebelum membuat Pull Request.
3. Selesaikan konflik merge bersama anggota yang bersangkutan.
