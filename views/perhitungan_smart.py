"""Halaman 4: Perhitungan SMART (Langkah demi Langkah)."""

import pandas as pd
import plotly.express as px
import streamlit as st
from smart import hitung_smart
from utils import validasi_penilaian


def render_perhitungan_smart() -> None:
    """Menampilkan langkah-langkah perhitungan metode SMART secara lengkap."""
    st.title("📐 Perhitungan SMART (Simple Multi-Attribute Rating Technique)")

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

    try:
        hasil = hitung_smart(
            df_penilaian.loc[kodes_supplier, kodes_kriteria].values,
            bobot_mentah,
            tipe_kriteria,
            nama_supplier,
        )
    except ValueError as e:
        st.error(f"Gagal menghitung SMART: {e}")
        return

    # 1. Normalisasi Bobot Kriteria
    st.subheader("1. Normalisasi Bobot Kriteria ($w_j = b_j / \\sum b_k$)")
    df_bobot = pd.DataFrame(
        {
            "Kode": kodes_kriteria,
            "Kriteria": nama_kriteria,
            "Tipe": tipe_kriteria,
            "Bobot Mentah": hasil["bobot_mentah"],
            "Bobot Ternormalisasi (w)": hasil["bobot_normalisasi"],
        }
    )
    st.dataframe(
        df_bobot.style.format({"Bobot Mentah": "{:.2f}", "Bobot Ternormalisasi (w)": "{:.4f}"}),
        use_container_width=True,
        hide_index=True,
    )

    fig_bobot = px.bar(
        df_bobot,
        x="Kriteria",
        y="Bobot Ternormalisasi (w)",
        text=df_bobot["Bobot Ternormalisasi (w)"].map(lambda v: f"{v:.4f}"),
        color="Bobot Ternormalisasi (w)",
        color_continuous_scale="Blues",
        title="Distribusi Bobot Ternormalisasi Kriteria",
    )
    fig_bobot.update_traces(textposition="outside")
    fig_bobot.update_layout(yaxis_range=[0, max(hasil["bobot_normalisasi"]) * 1.2], showlegend=False)
    st.plotly_chart(fig_bobot, use_container_width=True)

    # 2. Matriks Keputusan (X) & Nilai Min/Max
    st.subheader("2. Matriks Keputusan (X) & Nilai Min/Max")
    df_x = pd.DataFrame(hasil["matriks_keputusan"], index=nama_supplier, columns=kodes_kriteria)
    df_minmax = pd.DataFrame(
        [hasil["nilai_min"], hasil["nilai_max"]],
        index=["Nilai Min", "Nilai Max"],
        columns=kodes_kriteria,
    )
    st.dataframe(pd.concat([df_x, df_minmax]).style.format("{:.4f}"), use_container_width=True)

    # 3. Matriks Utilitas (U)
    st.subheader("3. Matriks Nilai Utilitas ($u_{ij}$)")
    st.caption(
        "Benefit: $u_{ij} = (x_{ij} - \\min) / (\\max - \\min)$ | "
        "Cost: $u_{ij} = (\\max - x_{ij}) / (\\max - \\min)$"
    )
    df_u = pd.DataFrame(hasil["matriks_utilitas"], index=nama_supplier, columns=kodes_kriteria)
    st.dataframe(df_u.style.format("{:.4f}"), use_container_width=True)

    # 4. Nilai Akhir & Ranking
    st.subheader("4. Nilai Akhir ($V_i = \\sum w_j \\cdot u_{ij}$) & Ranking")
    df_rank = pd.DataFrame(
        [
            {
                "Peringkat": item["peringkat"],
                "Supplier": item["supplier"],
                "Nilai Akhir (V)": item["nilai_akhir"],
            }
            for item in hasil["ranking"]
        ]
    )
    st.dataframe(
        df_rank.style.format({"Nilai Akhir (V)": "{:.4f}"}),
        use_container_width=True,
        hide_index=True,
    )
