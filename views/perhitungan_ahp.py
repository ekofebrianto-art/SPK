"""Halaman 5: Perhitungan AHP (Langkah demi Langkah & Uji Konsistensi)."""

import pandas as pd
import plotly.express as px
import streamlit as st
from ahp import hitung_ahp


def render_perhitungan_ahp() -> None:
    """Menampilkan langkah-langkah perhitungan AHP, uji konsistensi, dan grafik bobot."""
    st.title("🧮 Perhitungan AHP (Analytical Hierarchy Process)")

    df_kriteria = st.session_state.df_kriteria
    if len(df_kriteria) < 3:
        st.warning("Minimal harus ada 3 kriteria untuk menghitung AHP.")
        return

    kodes = df_kriteria["kode"].tolist()
    namas = df_kriteria["nama"].tolist()
    label_kriteria = [f"{k} - {n}" for k, n in zip(kodes, namas)]
    matriks = st.session_state.matriks_perbandingan

    try:
        hasil = hitung_ahp(matriks, label_kriteria)
    except ValueError as e:
        st.error(f"Terjadi kesalahan pada matriks perbandingan: {e}")
        return

    # 1. Matriks Perbandingan & Jumlah Kolom
    st.subheader("1. Matriks Perbandingan Berpasangan & Jumlah Kolom")
    df_matriks = pd.DataFrame(hasil["matriks_perbandingan"], index=kodes, columns=kodes)
    df_jumlah = pd.DataFrame([hasil["jumlah_kolom"]], index=["Jumlah Kolom"], columns=kodes)
    st.dataframe(pd.concat([df_matriks, df_jumlah]).style.format("{:.4f}"), use_container_width=True)

    # 2. Matriks Ternormalisasi & Bobot Prioritas
    st.subheader("2. Matriks Ternormalisasi & Bobot Prioritas")
    df_norm = pd.DataFrame(hasil["matriks_normalisasi"], index=kodes, columns=kodes)
    df_norm["Bobot Prioritas (w)"] = hasil["bobot"]
    st.dataframe(df_norm.style.format("{:.4f}"), use_container_width=True)

    # 3. Uji Konsistensi
    st.subheader("3. Uji Konsistensi (λmax, CI, CR)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("λmax", f"{hasil['lambda_max']:.4f}")
    c2.metric("Consistency Index (CI)", f"{hasil['ci']:.4f}")
    c3.metric("Random Index (RI)", f"{hasil['ri']:.4f}")
    c4.metric("Consistency Ratio (CR)", f"{hasil['cr']:.4f}")

    if hasil["konsisten"]:
        st.success(
            f"✅ **Matriks Konsisten!** Nilai CR = {hasil['cr']:.4f} ≤ 0.1000. "
            "Bobot kriteria valid dan dapat digunakan pada tahap SAW."
        )
    else:
        st.error(
            f"❌ **Matriks Tidak Konsisten!** Nilai CR = {hasil['cr']:.4f} > 0.1000. "
            "Proses ke metode SAW diblokir. Silakan perbaiki matriks perbandingan berpasangan."
        )
        st.markdown("#### 🔍 Petunjuk Perbaikan: Pasangan Kriteria Paling Tidak Konsisten")
        df_inkonsisten = pd.DataFrame(hasil["pasangan_inkonsisten"][:3])
        df_inkonsisten = df_inkonsisten.rename(
            columns={
                "kriteria_1": "Kriteria 1",
                "kriteria_2": "Kriteria 2",
                "nilai_input": "Nilai Input",
                "nilai_ideal": "Nilai Ideal (w1/w2)",
                "deviasi_rasio": "Rasio Deviasi",
            }
        )
        st.dataframe(
            df_inkonsisten.style.format(
                {"Nilai Input": "{:.4f}", "Nilai Ideal (w1/w2)": "{:.4f}", "Rasio Deviasi": "{:.4f}"}
            ),
            use_container_width=True,
            hide_index=True,
        )

    # 4. Diagram Batang Bobot Kriteria
    st.subheader("4. Grafik Bobot Prioritas Kriteria")
    df_chart = pd.DataFrame(
        {
            "Kriteria": label_kriteria,
            "Bobot": hasil["bobot"],
            "Persentase (%)": hasil["bobot"] * 100,
        }
    )
    fig = px.bar(
        df_chart,
        x="Kriteria",
        y="Bobot",
        text=df_chart["Bobot"].map(lambda v: f"{v:.4f}"),
        color="Bobot",
        color_continuous_scale="Blues",
        title="Distribusi Bobot Prioritas Kriteria (AHP)",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(yaxis_range=[0, max(hasil["bobot"]) * 1.2], showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
