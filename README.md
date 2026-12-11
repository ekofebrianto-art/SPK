# SPK Pemilihan Supplier (Metode Gabungan AHP - SAW)

Aplikasi web Sistem Pendukung Keputusan (SPK) untuk pemilihan supplier bahan baku menggunakan metode gabungan **Analytical Hierarchy Process (AHP)** dan **Simple Additive Weighting (SAW)** berbasis Python & Streamlit.

## Struktur Folder Proyek

```text
AHP-SAW/
├── app.py                      # Entry point & navigasi sidebar Streamlit
├── ahp.py                      # Fungsi murni perhitungan AHP (bobot, λmax, CI, CR)
├── saw.py                      # Fungsi murni perhitungan SAW (normalisasi, V_i, ranking)
├── utils.py                    # Data contoh, skala Saaty, validasi, impor/ekspor
├── requirements.txt            # Daftar dependensi Python
├── README.md                   # Dokumentasi proyek
├── views/                      # Modul halaman UI Streamlit
│   ├── beranda.py              # Beranda, panduan, muat data contoh & reset
│   ├── kriteria.py             # CRUD Data Kriteria
│   ├── supplier_penilaian.py   # CRUD Supplier, editor penilaian, & impor Excel/CSV
│   ├── perbandingan_ahp.py     # Input matriks perbandingan berpasangan (segitiga atas)
│   ├── perhitungan_ahp.py      # Langkah-langkah perhitungan AHP & uji konsistensi
│   ├── perhitungan_saw.py      # Langkah-langkah perhitungan SAW
│   ├── hasil_akhir.py          # Ranking akhir, grafik batang, radar chart, ekspor
│   └── sensitivitas.py         # Analisis sensitivitas bobot kriteria
└── tests/
    ├── conftest.py             # Konfigurasi sys.path untuk pytest
    ├── test_ahp.py             # Unit test modul ahp.py
    └── test_saw.py             # Unit test modul saw.py
```

## Cara Instalasi

```bash
pip install -r requirements.txt
```

## Cara Menjalankan Aplikasi

```bash
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser (biasanya di `http://localhost:8501`).

## Cara Menjalankan Unit Test

```bash
pytest -v
```
