"""Halaman 4: Input Matriks Perbandingan Berpasangan AHP."""

import numpy as np
import pandas as pd
import streamlit as st
from utils import KETERANGAN_SAATY, OPSI_SAATY


def _cari_indeks_saaty(nilai: float) -> int:
    """Mencari indeks opsi Saaty terdekat dari nilai float."""
    nilai_opsi = [v for _, v in OPSI_SAATY]
    selisih = [abs(v - nilai) for v in nilai_opsi]
    return int(np.argmin(selisih))


def render_perbandingan_ahp() -> None:
    """Menampilkan halaman input segitiga atas matriks perbandingan berpasangan AHP."""
    st.title("⚖️ Perbandingan Berpasangan AHP")

    df_kriteria = st.session_state.df_kriteria
    if len(df_kriteria) < 3:
        st.warning("Minimal harus ada 3 kriteria untuk melakukan perbandingan berpasangan.")
        return

    kodes = df_kriteria["kode"].tolist()
    namas = df_kriteria["nama"].tolist()
    n = len(kodes)

    if st.session_state.matriks_perbandingan.shape != (n, n):
        st.session_state.matriks_perbandingan = np.ones((n, n), dtype=float)

    matriks = st.session_state.matriks_perbandingan.copy()

    col_input, col_skala = st.columns([3, 2])

    with col_input:
        st.subheader("Input Segitiga Atas (Skala Saaty 1–9)")
        st.caption("Diagonal bernilai 1 dan segitiga bawah terisi otomatis sebagai nilai kebalikan (1/x).")

        label_opsi = [lbl for lbl, _ in OPSI_SAATY]
        nilai_opsi = [val for _, val in OPSI_SAATY]

        for i in range(n):
            for j in range(i + 1, n):
                idx_default = _cari_indeks_saaty(matriks[i, j])
                pilihan = st.selectbox(
                    f"**{kodes[i]} ({namas[i]})** dibandingkan **{kodes[j]} ({namas[j]})**",
                    options=range(len(OPSI_SAATY)),
                    format_func=lambda x: label_opsi[x],
                    index=idx_default,
                    key=f"ahp_pair_{i}_{j}",
                )
                val = nilai_opsi[pilihan]
                matriks[i, j] = val
                matriks[j, i] = 1.0 / val

        if st.button("💾 Simpan Matriks Perbandingan", type="primary"):
            st.session_state.matriks_perbandingan = matriks
            st.success("Matriks perbandingan berpasangan berhasil disimpan!")

    with col_skala:
        st.subheader("Keterangan Skala Saaty")
        st.dataframe(pd.DataFrame(KETERANGAN_SAATY), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Pratinjau Matriks Perbandingan Lengkap")
    df_preview = pd.DataFrame(matriks, index=kodes, columns=kodes)
    st.dataframe(df_preview.style.format("{:.4f}"), use_container_width=True)
