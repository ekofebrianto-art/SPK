"""Halaman 6: Analisis Sensitivitas Bobot Kriteria (SMART)."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from smart import hitung_smart, normalisasi_bobot
from utils import validasi_penilaian


def render_sensitivitas() -> None:
    """Menampilkan simulasi perubahan bobot satu kriteria dan dampaknya pada ranking."""
    st.title("🎛️ Analisis Sensitivitas")
    st.info(
        "Ubah bobot ternormalisasi salah satu kriteria menggunakan slider di bawah. "
        "Bobot kriteria lainnya akan disesuaikan secara proporsional agar total bobot tetap **1.0000**."
    )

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

    kodes_kriteria = df_kriteria["kode"].tolist()
    nama_kriteria = df_kriteria["nama"].tolist()
    tipe_kriteria = df_kriteria["tipe"].tolist()
    bobot_mentah = df_kriteria["bobot"].astype(float).tolist()
    kodes_supplier = df_supplier["kode"].tolist()
    nama_supplier = [f"{r['kode']} - {r['nama']}" for _, r in df_supplier.iterrows()]
    matriks_x = df_penilaian.loc[kodes_supplier, kodes_kriteria].values

    bobot_awal = normalisasi_bobot(bobot_mentah)
    label_kriteria = [f"{k} - {n}" for k, n in zip(kodes_kriteria, nama_kriteria)]

    idx_pilih = st.selectbox(
        "Pilih Kriteria yang Ingin Diubah Bobotnya:",
        options=range(len(kodes_kriteria)),
        format_func=lambda i: f"{label_kriteria[i]} (Bobot awal: {bobot_awal[i]:.4f})",
    )

    bobot_baru_pilih = st.slider(
        f"Bobot Baru untuk {label_kriteria[idx_pilih]}:",
        min_value=0.01,
        max_value=0.90,
        value=float(round(bobot_awal[idx_pilih], 2)),
        step=0.01,
    )

    bobot_baru = bobot_awal.copy()
    sisa_awal = np.sum(bobot_awal) - bobot_awal[idx_pilih]
    sisa_baru = 1.0 - bobot_baru_pilih
    for i in range(len(bobot_baru)):
        if i == idx_pilih:
            bobot_baru[i] = bobot_baru_pilih
        else:
            bobot_baru[i] = (
                (bobot_awal[i] / sisa_awal) * sisa_baru
                if sisa_awal > 0
                else sisa_baru / (len(bobot_baru) - 1)
            )

    smart_awal = hitung_smart(matriks_x, bobot_awal, tipe_kriteria, nama_supplier)
    smart_baru = hitung_smart(matriks_x, bobot_baru, tipe_kriteria, nama_supplier)

    st.subheader("Perbandingan Bobot Kriteria")
    df_bobot_cmp = pd.DataFrame(
        {
            "Kriteria": label_kriteria,
            "Bobot Awal": bobot_awal,
            "Bobot Simulasi": bobot_baru,
        }
    )
    st.dataframe(
        df_bobot_cmp.style.format({"Bobot Awal": "{:.4f}", "Bobot Simulasi": "{:.4f}"}),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Dampak Perubahan pada Ranking Supplier")
    map_awal = {r["supplier"]: r for r in smart_awal["ranking"]}
    df_cmp = pd.DataFrame(
        [
            {
                "Supplier": r["supplier"],
                "Skor Awal": map_awal[r["supplier"]]["nilai_akhir"],
                "Peringkat Awal": map_awal[r["supplier"]]["peringkat"],
                "Skor Simulasi": r["nilai_akhir"],
                "Peringkat Simulasi": r["peringkat"],
                "Perubahan Peringkat": map_awal[r["supplier"]]["peringkat"] - r["peringkat"],
            }
            for r in smart_baru["ranking"]
        ]
    )
    st.dataframe(
        df_cmp.style.format({"Skor Awal": "{:.4f}", "Skor Simulasi": "{:.4f}"}),
        use_container_width=True,
        hide_index=True,
    )

    fig = px.bar(
        df_cmp,
        x="Supplier",
        y=["Skor Awal", "Skor Simulasi"],
        barmode="group",
        title="Perbandingan Nilai Akhir Awal vs Simulasi",
    )
    st.plotly_chart(fig, use_container_width=True)
