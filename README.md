# SPK Prioritas Pengembangan Jaringan ICONNET PT PLN di Sumatera (Metode SMART)

Aplikasi web Sistem Pendukung Keputusan (SPK) untuk menentukan prioritas provinsi di Pulau Sumatera yang paling layak dikembangkan jaringan **ICONNET** oleh **PT PLN** menggunakan metode **SMART (Simple Multi-Attribute Rating Technique)** berbasis Python & Streamlit.

## Studi Kasus

- **Tujuan:** Menentukan peringkat prioritas provinsi di Sumatera untuk ekspansi jaringan ICONNET.
- **Kriteria Contoh:**
  - `C1` Potensi Pelanggan / Kepadatan (Benefit, Jiwa/km², Bobot 30)
  - `C2` Pelanggan Listrik PLN (Benefit, Ribu Pelanggan, Bobot 25)
  - `C3` Kesiapan Infrastruktur Fiber (Benefit, %, Bobot 20)
  - `C4` Estimasi Biaya Investasi / CAPEX (Cost, Miliar Rp, Bobot 15)
  - `C5` Tingkat Kompetisi ISP (Cost, Skala 1–10, Bobot 10)
- **Alternatif Contoh:** 6 Provinsi di Sumatera (`A1` Sumatera Utara, `A2` Sumatera Selatan, `A3` Riau, `A4` Lampung, `A5` Sumatera Barat, `A6` Jambi).

## Struktur Folder Proyek

```text
AHP-SAW/
├── app.py                      # Entry point & navigasi sidebar Streamlit
├── smart.py                    # Fungsi murni perhitungan SMART (normalisasi bobot, utilitas, ranking)
├── utils.py                    # Data contoh, validasi, template impor, & ekspor Excel/CSV
├── requirements.txt            # Daftar dependensi Python
├── README.md                   # Dokumentasi proyek
├── views/                      # Modul halaman UI Streamlit
│   ├── beranda.py              # Beranda, panduan, muat data contoh & reset
│   ├── kriteria.py             # CRUD Data Kriteria & Bobot
│   ├── supplier_penilaian.py   # CRUD Provinsi, editor penilaian, & impor Excel/CSV
│   ├── perhitungan_smart.py    # Langkah-langkah perhitungan SMART
│   ├── hasil_akhir.py          # Ranking akhir, grafik batang, radar chart, ekspor
│   └── sensitivitas.py         # Analisis sensitivitas bobot kriteria
└── tests/
    ├── conftest.py             # Konfigurasi sys.path untuk pytest
    └── test_smart.py           # Unit test modul smart.py
```

## Cara Instalasi

```bash
pip install -r requirements.txt
```

## Cara Menjalankan Aplikasi

```bash
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser pada `http://localhost:8501`.

## Cara Menjalankan Unit Test

```bash
pytest tests/test_smart.py -v
```
