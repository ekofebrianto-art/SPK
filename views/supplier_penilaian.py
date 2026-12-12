"""Halaman 3: Manajemen Data Supplier & Penilaian."""

import pandas as pd
import streamlit as st
from utils import baca_file_impor, buat_template_impor, validasi_penilaian


def render_supplier_penilaian() -> None:
    """Menampilkan halaman CRUD Supplier, editor penilaian, dan impor Excel/CSV."""
    st.title("🗺️ Data Provinsi & Penilaian")

    tab1, tab2 = st.tabs(["1️⃣ Data Provinsi", "2️⃣ Matriks Penilaian & Impor"])

    with tab1:
        st.subheader("Daftar Provinsi")
        df_sup_lama = st.session_state.df_supplier.copy()
        edited_sup = st.data_editor(
            df_sup_lama,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "kode": st.column_config.TextColumn("Kode", max_chars=10, required=True),
                "nama": st.column_config.TextColumn("Nama Provinsi", max_chars=150, required=True),
                "kontak": st.column_config.TextColumn("Region PLN", max_chars=50),
                "keterangan": st.column_config.TextColumn("Keterangan", max_chars=200),
            },
            key="editor_supplier",
        )

        if st.button("💾 Simpan Data Provinsi", type="primary"):
            edited_sup = edited_sup.dropna(how="all").reset_index(drop=True)
            if edited_sup["kode"].astype(str).str.strip().eq("").any():
                st.error("Kode provinsi tidak boleh kosong.")
                return
            if edited_sup["kode"].astype(str).str.strip().duplicated().any():
                st.error("Kode provinsi tidak boleh ganda.")
                return
            if edited_sup["nama"].astype(str).str.strip().eq("").any():
                st.error("Nama provinsi tidak boleh kosong.")
                return

            st.session_state.df_supplier = edited_sup

            # Sinkronkan baris pada df_penilaian
            kode_kriteria = st.session_state.df_kriteria["kode"].tolist()
            kode_sup = edited_sup["kode"].tolist()
            df_pen_lama = st.session_state.df_penilaian.copy()
            df_pen_baru = pd.DataFrame(0.0, index=kode_sup, columns=kode_kriteria)
            df_pen_baru.index.name = "kode_provinsi"
            for s in kode_sup:
                if s in df_pen_lama.index:
                    for k in kode_kriteria:
                        if k in df_pen_lama.columns:
                            df_pen_baru.loc[s, k] = df_pen_lama.loc[s, k]
            st.session_state.df_penilaian = df_pen_baru
            st.success("Data provinsi berhasil disimpan!")

    with tab2:
        df_kriteria = st.session_state.df_kriteria
        df_supplier = st.session_state.df_supplier

        if df_kriteria.empty or df_supplier.empty:
            st.warning("Pastikan Data Kriteria dan Data Provinsi sudah terisi terlebih dahulu.")
            return

        st.subheader("Impor Penilaian dari Excel / CSV")
        col_dl, col_up = st.columns([1, 2])
        with col_dl:
            template_bytes = buat_template_impor(df_kriteria, df_supplier)
            st.download_button(
                label="📥 Unduh Template Excel",
                data=template_bytes,
                file_name="template_penilaian_provinsi.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with col_up:
            uploaded = st.file_uploader("Unggah file (.xlsx atau .csv)", type=["xlsx", "csv"])
            if uploaded is not None:
                try:
                    df_impor = baca_file_impor(uploaded, df_kriteria, df_supplier)
                    st.session_state.df_penilaian = df_impor
                    st.success("Data penilaian berhasil diimpor!")
                except ValueError as e:
                    st.error(f"Gagal impor: {e}")

        st.divider()
        st.subheader("Editor Matriks Penilaian Provinsi")
        st.caption("Kriteria bertipe **Cost** wajib bernilai **> 0**. Tidak boleh ada nilai kosong atau negatif.")

        edited_pen = st.data_editor(
            st.session_state.df_penilaian,
            use_container_width=True,
            key="editor_penilaian",
        )

        if st.button("💾 Simpan Matriks Penilaian", type="primary"):
            errors = validasi_penilaian(edited_pen, df_kriteria)
            if errors:
                for err in errors:
                    st.error(err)
            else:
                st.session_state.df_penilaian = edited_pen.astype(float)
                st.success("Matriks penilaian berhasil disimpan!")
