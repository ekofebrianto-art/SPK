"""Halaman 6: Perhitungan SAW (Langkah demi Langkah)."""

import pandas as pd
import streamlit as st
from ahp import hitung_ahp
from saw import hitung_saw
from utils import validasi_penilaian


def render_perhitungan_saw() -> None:
    """Menampilkan langkah-langkah perhitungan metode SAW menggunakan bobot AHP."""
    st.title("📐 Perhitungan SAW (Simple Additive Weighting)")

    df_kriteria = st.session_state.df_kriteria
    df_supplier = st.session_state.df_supplier
    df_penilaian = st.session_state.df_penilaian

    if df_kriteria.empty or df_supplier.empty or df_penilaian.empty:
        st.warning("Data Kriteria, Supplier, atau Penilaian masih kosong.")
        return

    errors_pen = validasi_penilaian(df_penilaian, df_kriteria)
    if errors_pen:
        for err in errors_pen:
            st.error(err)
        return

    # Validasi konsistensi AHP terlebih dahulu
    try:
        hasil_ahp = hitung_ahp(
            st.session_state.matriks_perbandingan,
            df_kriteria["kode"].tolist(),
        )
    except ValueError as e:
        st.error(f"Kesalahan pada matriks AHP: {e}")
        return

    if not hasil_ahp["konsisten"]:
        st.error(
            f"⛔ **Proses SAW Diblokir!** Matriks AHP belum konsisten (CR = {hasil_ahp['cr']:.4f} > 0.1000). "
            "Silakan perbaiki di halaman **Perbandingan Berpasangan AHP** terlebih dahulu."
        )
        return

    kodes_kriteria = df_kriteria["kode"].tolist()
    tipe_kriteria = df_kriteria["tipe"].tolist()
    kodes_supplier = df_supplier["kode"].tolist()
    nama_supplier = [
        f"{row['kode']} - {row['nama']}" for _, row in df_supplier.iterrows()
    ]

    try:
        hasil_saw = hitung_saw(
            df_penilaian.loc[kodes_supplier, kodes_kriteria].values,
            hasil_ahp["bobot"],
            tipe_kriteria,
            nama_supplier,
        )
    except ValueError as e:
        st.error(f"Gagal menghitung SAW: {e}")
        return

    # 1. Matriks Keputusan (X)
    st.subheader("1. Matriks Keputusan (X)")
    df_x = pd.DataFrame(hasil_saw["matriks_keputusan"], index=nama_supplier, columns=kodes_kriteria)
    st.dataframe(df_x.style.format("{:.4f}"), use_container_width=True)

    # 2. Matriks Ternormalisasi (R)
    st.subheader("2. Matriks Ternormalisasi (R)")
    st.caption("Benefit: $r_{ij} = x_{ij} / \\max(x_j)$ | Cost: $r_{ij} = \\min(x_j) / x_{ij}$")
    df_r = pd.DataFrame(hasil_saw["matriks_normalisasi"], index=nama_supplier, columns=kodes_kriteria)
    st.dataframe(df_r.style.format("{:.4f}"), use_container_width=True)

    # 3. Nilai Preferensi & Ranking
    st.subheader("3. Nilai Preferensi ($V_i = \\sum w_j \\cdot r_{ij}$) & Ranking")
    df_rank = pd.DataFrame(
        [
            {
                "Peringkat": item["peringkat"],
                "Supplier": item["supplier"],
                "Nilai Preferensi (V)": item["nilai_preferensi"],
            }
            for item in hasil_saw["ranking"]
        ]
    )
    st.dataframe(
        df_rank.style.format({"Nilai Preferensi (V)": "{:.4f}"}),
        use_container_width=True,
        hide_index=True,
    )
