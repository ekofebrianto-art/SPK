"""Halaman 2: Manajemen Data Kriteria & Bobot SMART."""

import pandas as pd
import streamlit as st
from utils import validasi_kriteria


def render_kriteria() -> None:
    """Menampilkan halaman CRUD Data Kriteria dan Bobot Kepentingan SMART."""
    st.title("📋 Data Kriteria & Bobot")
    st.info(
        "Kriteria harus berjumlah **3 sampai 10**. Masukkan bobot kepentingan mentah (> 0) "
        "pada kolom **Bobot** (misalnya skala 1–100); sistem akan menormalisasinya otomatis menjadi total 1.0."
    )

    df_lama = st.session_state.df_kriteria.copy()

    edited_df = st.data_editor(
        df_lama,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "kode": st.column_config.TextColumn("Kode", max_chars=10, required=True),
            "nama": st.column_config.TextColumn("Nama Kriteria", max_chars=100, required=True),
            "tipe": st.column_config.SelectboxColumn(
                "Tipe", options=["Benefit", "Cost"], required=True
            ),
            "satuan": st.column_config.TextColumn("Satuan", max_chars=50),
            "bobot": st.column_config.NumberColumn(
                "Bobot", min_value=0.01, step=1.0, format="%.2f", required=True
            ),
        },
        key="editor_kriteria",
    )

    if st.button("💾 Simpan Perubahan Kriteria", type="primary"):
        edited_df = edited_df.dropna(how="all").reset_index(drop=True)
        errors = validasi_kriteria(edited_df)
        if errors:
            for err in errors:
                st.error(err)
            return

        kode_baru = edited_df["kode"].tolist()
        st.session_state.df_kriteria = edited_df

        # Sinkronkan kolom pada df_penilaian
        df_penilaian = st.session_state.df_penilaian.copy()
        if not st.session_state.df_supplier.empty:
            supplier_kodes = st.session_state.df_supplier["kode"].tolist()
            df_baru = pd.DataFrame(0.0, index=supplier_kodes, columns=kode_baru)
            df_baru.index.name = "kode_provinsi"
            for k in kode_baru:
                if k in df_penilaian.columns:
                    for s in supplier_kodes:
                        if s in df_penilaian.index:
                            df_baru.loc[s, k] = df_penilaian.loc[s, k]
            st.session_state.df_penilaian = df_baru

        st.success("Data kriteria dan bobot berhasil disimpan!")
