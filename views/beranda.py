"""Halaman 1: Beranda & Panduan Penggunaan (Metode SMART)."""

import pandas as pd
import streamlit as st
from utils import get_data_contoh


def render_beranda() -> None:
    """Menampilkan halaman beranda, penjelasan metode SMART, rumus, dan tombol data contoh."""
    st.title("🌐 SPK Prioritas Pengembangan Jaringan ICONNET PT PLN")
    st.subheader("Studi Kasus: Provinsi di Pulau Sumatera (Metode SMART)")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("📥 Muat Data Contoh", type="primary", use_container_width=True):
            contoh = get_data_contoh()
            st.session_state.df_kriteria = contoh["kriteria"].copy()
            st.session_state.df_supplier = contoh["supplier"].copy()
            st.session_state.df_penilaian = contoh["penilaian"].copy()
            st.success("Data contoh (5 kriteria beserta bobot, 10 provinsi di Sumatera) berhasil dimuat!")

    with col2:
        if st.button("🗑️ Reset Semua Data", use_container_width=True):
            st.session_state.df_kriteria = pd.DataFrame(
                columns=["kode", "nama", "tipe", "satuan", "bobot"]
            )
            st.session_state.df_supplier = pd.DataFrame(
                columns=["kode", "nama", "kontak", "keterangan"]
            )
            st.session_state.df_penilaian = pd.DataFrame()
            st.warning("Seluruh data telah direset. Silakan input data baru atau muat data contoh.")

    st.divider()

    st.markdown(
        """
        ### 💡 Konsep Metode SMART
        **SMART (Simple Multi-Attribute Rating Technique)** adalah metode pengambilan keputusan multikriteria
        yang menghitung nilai utilitas setiap alternatif pada masing-masing kriteria, lalu mengalikan dengan
        bobot kriteria yang telah dinormalisasi.

        ### 📐 Rumus Utama SMART
        1. **Normalisasi Bobot Kriteria:**
           $$w_j = \\frac{b_j}{\\sum_{k=1}^{n} b_k}$$
        2. **Nilai Utilitas ($u_{ij}$):**
           - Kriteria **Benefit**: $u_{ij} = \\frac{x_{ij} - \\min(x_j)}{\\max(x_j) - \\min(x_j)}$
           - Kriteria **Cost**: $u_{ij} = \\frac{\\max(x_j) - x_{ij}}{\\max(x_j) - \\min(x_j)}$
        3. **Nilai Akhir / Evaluasi ($V_i$):**
           $$V_i = \\sum_{j=1}^{n} w_j \\cdot u_{ij}$$

        ### 📝 Langkah Penggunaan
        1. Kelola **Data Kriteria & Bobot** (minimal 3, maksimal 10 kriteria).
        2. Kelola **Data Provinsi & Penilaian** (input manual atau impor Excel/CSV).
        3. Lihat langkah perhitungan pada halaman **Perhitungan SMART**.
        4. Lihat **Hasil Akhir & Visualisasi** (grafik batang, radar chart, ekspor Excel/CSV).
        5. Gunakan **Analisis Sensitivitas** untuk menguji perubahan bobot kriteria.
        """
    )
