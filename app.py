"""Aplikasi Web SPK Prioritas Pengembangan Jaringan ICONNET PT PLN (Metode SMART)."""

import streamlit as st

from utils import get_data_contoh
from views.beranda import render_beranda
from views.kriteria import render_kriteria
from views.supplier_penilaian import render_supplier_penilaian
from views.perhitungan_smart import render_perhitungan_smart
from views.hasil_akhir import render_hasil_akhir
from views.sensitivitas import render_sensitivitas

st.set_page_config(
    page_title="SPK Prioritas ICONNET Sumatera (SMART)",
    page_icon="🌐",
    layout="wide",
)


def init_session_state() -> None:
    """Menginisialisasi st.session_state dengan data contoh saat pertama kali dibuka."""
    if "initialized" not in st.session_state:
        contoh = get_data_contoh()
        st.session_state.df_kriteria = contoh["kriteria"].copy()
        st.session_state.df_supplier = contoh["supplier"].copy()
        st.session_state.df_penilaian = contoh["penilaian"].copy()
        st.session_state.initialized = True


def main() -> None:
    """Fungsi utama untuk navigasi sidebar dan rendering halaman."""
    init_session_state()

    st.sidebar.title("🧭 Navigasi SPK")
    st.sidebar.caption("Metode SMART")

    menu = st.sidebar.radio(
        "Pilih Halaman:",
        [
            "1. Beranda & Panduan",
            "2. Data Kriteria & Bobot",
            "3. Data Provinsi & Penilaian",
            "4. Perhitungan SMART",
            "5. Hasil Akhir & Visualisasi",
            "6. Analisis Sensitivitas",
        ],
    )

    if menu == "1. Beranda & Panduan":
        render_beranda()
    elif menu == "2. Data Kriteria & Bobot":
        render_kriteria()
    elif menu == "3. Data Provinsi & Penilaian":
        render_supplier_penilaian()
    elif menu == "4. Perhitungan SMART":
        render_perhitungan_smart()
    elif menu == "5. Hasil Akhir & Visualisasi":
        render_hasil_akhir()
    elif menu == "6. Analisis Sensitivitas":
        render_sensitivitas()


if __name__ == "__main__":
    main()
