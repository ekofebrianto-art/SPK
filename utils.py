"""Modul utilitas: data contoh, validasi, impor, dan ekspor untuk metode SMART."""

import io
from typing import Any
import pandas as pd


def get_data_contoh() -> dict[str, Any]:
    """Mengembalikan data contoh studi kasus prioritas pengembangan jaringan ICONNET PT PLN di Sumatera."""
    df_kriteria = pd.DataFrame(
        [
            {"kode": "C1", "nama": "Potensi Pelanggan (Kepadatan)", "tipe": "Benefit", "satuan": "Jiwa/km²", "bobot": 30.0},
            {"kode": "C2", "nama": "Pelanggan Listrik PLN", "tipe": "Benefit", "satuan": "Ribu Pelanggan", "bobot": 25.0},
            {"kode": "C3", "nama": "Kesiapan Infrastruktur Fiber", "tipe": "Benefit", "satuan": "%", "bobot": 20.0},
            {"kode": "C4", "nama": "Estimasi Biaya Investasi (CAPEX)", "tipe": "Cost", "satuan": "Miliar Rp", "bobot": 15.0},
            {"kode": "C5", "nama": "Tingkat Kompetisi ISP", "tipe": "Cost", "satuan": "Skala 1-10", "bobot": 10.0},
        ]
    )

    df_supplier = pd.DataFrame(
        [
            {"kode": "A1", "nama": "Sumatera Utara", "kontak": "Region Sumbagut", "keterangan": "Pusat ekonomi & populasi terbesar"},
            {"kode": "A2", "nama": "Sumatera Selatan", "kontak": "Region Sumbagsel", "keterangan": "Konektivitas industri & perkotaan"},
            {"kode": "A3", "nama": "Riau", "kontak": "Region Sumbagteng", "keterangan": "Pertumbuhan kawasan bisnis & migas"},
            {"kode": "A4", "nama": "Lampung", "kontak": "Region Sumbagsel", "keterangan": "Gerbang Sumatera dengan kepadatan tinggi"},
            {"kode": "A5", "nama": "Sumatera Barat", "kontak": "Region Sumbagteng", "keterangan": "Potensi pendidikan & UMKM"},
            {"kode": "A6", "nama": "Jambi", "kontak": "Region Sumbagsel", "keterangan": "Ekspansi jaringan bertahap"},
        ]
    )

    df_penilaian = pd.DataFrame(
        {
            "C1": [205.0, 95.0, 75.0, 260.0, 135.0, 72.0],
            "C2": [3800.0, 2200.0, 1950.0, 2400.0, 1500.0, 1050.0],
            "C3": [85.0, 75.0, 78.0, 80.0, 70.0, 62.0],
            "C4": [45.0, 38.0, 36.0, 32.0, 30.0, 28.0],
            "C5": [8.0, 6.0, 7.0, 6.5, 5.0, 4.0],
        },
        index=["A1", "A2", "A3", "A4", "A5", "A6"],
    )
    df_penilaian.index.name = "kode_supplier"

    return {
        "kriteria": df_kriteria,
        "supplier": df_supplier,
        "penilaian": df_penilaian,
    }


def validasi_kriteria(df_kriteria: pd.DataFrame) -> list[str]:
    """Memvalidasi tabel kriteria (jumlah 3-10, kode/nama unik, tipe & bobot valid)."""
    errors: list[str] = []
    if len(df_kriteria) < 3 or len(df_kriteria) > 10:
        errors.append("Jumlah kriteria harus antara 3 sampai 10.")

    if df_kriteria["kode"].astype(str).str.strip().eq("").any():
        errors.append("Kode kriteria tidak boleh kosong.")
    if df_kriteria["nama"].astype(str).str.strip().eq("").any():
        errors.append("Nama kriteria tidak boleh kosong.")

    if df_kriteria["kode"].astype(str).str.strip().duplicated().any():
        errors.append("Kode kriteria tidak boleh ganda.")
    if df_kriteria["nama"].astype(str).str.strip().str.lower().duplicated().any():
        errors.append("Nama kriteria tidak boleh ganda.")

    if not df_kriteria["tipe"].isin(["Benefit", "Cost"]).all():
        errors.append("Tipe kriteria harus bernilai 'Benefit' atau 'Cost'.")

    bobot = pd.to_numeric(df_kriteria["bobot"], errors="coerce")
    if bobot.isna().any() or (bobot <= 0).any():
        errors.append("Bobot kriteria harus berupa angka lebih besar dari 0.")

    return errors


def validasi_penilaian(df_penilaian: pd.DataFrame, df_kriteria: pd.DataFrame) -> list[str]:
    """Memvalidasi matriks penilaian supplier per kriteria."""
    errors: list[str] = []
    if df_penilaian.empty:
        errors.append("Tabel penilaian masih kosong.")
        return errors

    if df_penilaian.isna().any().any():
        errors.append("Semua sel penilaian wajib diisi (tidak boleh kosong).")

    for _, row in df_kriteria.iterrows():
        kode = row["kode"]
        if kode not in df_penilaian.columns:
            errors.append(f"Kolom kriteria '{kode}' tidak ditemukan pada tabel penilaian.")
            continue

        kolom = pd.to_numeric(df_penilaian[kode], errors="coerce")
        if kolom.isna().any():
            errors.append(f"Nilai pada kriteria '{kode}' harus berupa angka.")
            continue

        if (kolom < 0).any():
            errors.append(f"Nilai pada kriteria '{kode}' tidak boleh negatif.")

    return errors


def buat_template_impor(df_kriteria: pd.DataFrame, df_supplier: pd.DataFrame) -> bytes:
    """Membuat file template Excel (.xlsx) untuk impor penilaian supplier."""
    kolom_kriteria = df_kriteria["kode"].tolist()
    df_template = pd.DataFrame(
        0.0,
        index=df_supplier["kode"].tolist(),
        columns=kolom_kriteria,
    )
    df_template.index.name = "kode_supplier"

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_template.reset_index().to_excel(writer, index=False, sheet_name="Penilaian")
    return buffer.getvalue()


def baca_file_impor(
    uploaded_file: Any,
    df_kriteria: pd.DataFrame,
    df_supplier: pd.DataFrame,
) -> pd.DataFrame:
    """Membaca dan memvalidasi file CSV atau Excel hasil unggahan pengguna."""
    nama_file = uploaded_file.name.lower()
    if nama_file.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif nama_file.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
    else:
        raise ValueError("Format file harus berupa .csv atau .xlsx.")

    if "kode_supplier" not in df.columns:
        raise ValueError("File harus memiliki kolom 'kode_supplier'.")

    df = df.set_index("kode_supplier")
    kolom_wajib = df_kriteria["kode"].tolist()
    kolom_kurang = [k for k in kolom_wajib if k not in df.columns]
    if kolom_kurang:
        raise ValueError(f"Kolom kriteria berikut tidak ditemukan: {', '.join(kolom_kurang)}")

    supplier_wajib = df_supplier["kode"].tolist()
    supplier_kurang = [s for s in supplier_wajib if s not in df.index]
    if supplier_kurang:
        raise ValueError(f"Kode supplier berikut tidak ditemukan: {', '.join(supplier_kurang)}")

    df_hasil = df.loc[supplier_wajib, kolom_wajib].apply(pd.to_numeric, errors="coerce")
    errors = validasi_penilaian(df_hasil, df_kriteria)
    if errors:
        raise ValueError(" ".join(errors))

    return df_hasil


def ekspor_excel(
    df_data: pd.DataFrame,
    df_bobot: pd.DataFrame,
    df_utilitas: pd.DataFrame,
    df_ranking: pd.DataFrame,
) -> bytes:
    """Mengekspor seluruh hasil perhitungan SMART ke file Excel multi-sheet."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_data.to_excel(writer, sheet_name="Data_Penilaian")
        df_bobot.to_excel(writer, index=False, sheet_name="Bobot_SMART")
        df_utilitas.to_excel(writer, sheet_name="Matriks_Utilitas")
        df_ranking.to_excel(writer, index=False, sheet_name="Ranking_Akhir")
    return buffer.getvalue()


def ekspor_csv(df_ranking: pd.DataFrame) -> bytes:
    """Mengekspor tabel ranking akhir ke format CSV."""
    return df_ranking.to_csv(index=False).encode("utf-8")
