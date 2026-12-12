"""Halaman 5: Hasil Akhir, Visualisasi, dan Ekspor Laporan (SMART)."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from smart import hitung_smart
from utils import ekspor_csv, ekspor_excel, validasi_penilaian


def render_hasil_akhir() -> None:
    """Menampilkan ranking akhir, highlight pemenang, grafik batang, radar chart, dan ekspor."""
    st.title("🏆 Hasil Akhir & Visualisasi")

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

    ranking = hasil["ranking"]
    terbaik = ranking[0]
    idx_kriteria_dominan = int(np.argmax(terbaik["kontribusi"]))
    kriteria_dominan = f"{kodes_kriteria[idx_kriteria_dominan]} ({nama_kriteria[idx_kriteria_dominan]})"

    st.success(
        f"🥇 **Provinsi Prioritas Terbaik:** **{terbaik['supplier']}** dengan nilai akhir "
        f"**{terbaik['nilai_akhir']:.4f}**. Kontribusi terbesar berasal dari kriteria "
        f"**{kriteria_dominan}** ({terbaik['kontribusi'][idx_kriteria_dominan]:.4f})."
    )

    df_rank = pd.DataFrame(
        [
            {
                "Peringkat": item["peringkat"],
                "Provinsi": item["supplier"],
                "Nilai Akhir (V)": item["nilai_akhir"],
            }
            for item in ranking
        ]
    )

    col_tbl, col_bar = st.columns([1, 1.3])
    with col_tbl:
        st.subheader("Tabel Ranking Akhir")
        st.dataframe(
            df_rank.style.format({"Nilai Akhir (V)": "{:.4f}"}),
            use_container_width=True,
            hide_index=True,
        )

    with col_bar:
        st.subheader("Grafik Batang Ranking Provinsi")
        fig_bar = px.bar(
            df_rank,
            x="Nilai Akhir (V)",
            y="Provinsi",
            orientation="h",
            text=df_rank["Nilai Akhir (V)"].map(lambda v: f"{v:.4f}"),
            color="Nilai Akhir (V)",
            color_continuous_scale="Teal",
        )
        fig_bar.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
        fig_bar.update_traces(textposition="outside")
        st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    st.subheader("🕸️ Radar Chart Kontribusi Kriteria")
    pilihan_sup = st.multiselect(
        "Pilih 1 sampai 3 provinsi untuk dibandingkan:",
        options=nama_supplier,
        default=[item["supplier"] for item in ranking[: min(3, len(ranking))]],
        max_selections=3,
    )

    if pilihan_sup:
        fig_radar = go.Figure()
        for sup_name in pilihan_sup:
            item_sup = next(r for r in ranking if r["supplier"] == sup_name)
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=item_sup["kontribusi"],
                    theta=[f"{k} ({n})" for k, n in zip(kodes_kriteria, nama_kriteria)],
                    fill="toself",
                    name=sup_name,
                )
            )
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True)),
            showlegend=True,
            title="Perbandingan Kontribusi Terbobot (w × u) per Kriteria",
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    st.divider()

    st.subheader("📥 Unduh Laporan Lengkap")
    df_bobot = pd.DataFrame(
        {
            "Kode": kodes_kriteria,
            "Nama Kriteria": nama_kriteria,
            "Tipe": tipe_kriteria,
            "Bobot Mentah": hasil["bobot_mentah"],
            "Bobot Ternormalisasi": hasil["bobot_normalisasi"],
        }
    )
    df_utilitas = pd.DataFrame(
        hasil["matriks_utilitas"],
        index=nama_supplier,
        columns=kodes_kriteria,
    )
    df_data = df_penilaian.loc[kodes_supplier, kodes_kriteria].copy()
    df_data.index = nama_supplier

    col_ex, col_csv = st.columns(2)
    with col_ex:
        excel_bytes = ekspor_excel(df_data, df_bobot, df_utilitas, df_rank)
        st.download_button(
            label="📊 Unduh Laporan Excel (.xlsx)",
            data=excel_bytes,
            file_name="laporan_spk_smart.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with col_csv:
        csv_bytes = ekspor_csv(df_rank)
        st.download_button(
            label="📄 Unduh Ranking CSV (.csv)",
            data=csv_bytes,
            file_name="ranking_supplier_smart.csv",
            mime="text/csv",
            use_container_width=True,
        )
