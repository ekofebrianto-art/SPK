"""Modul utilitas: data contoh, validasi, impor, dan ekspor untuk metode SMART."""

import io
from typing import Any
import pandas as pd


def get_data_contoh() -> dict[str, Any]:
    """Mengembalikan data contoh studi kasus prioritas pengembangan jaringan ICONNET PT PLN di Sumatera."""
    df_kriteria = pd.DataFrame(
        [
            {"kode": "C01", "nama": "Jumlah Penduduk", "tipe": "Benefit", "satuan": "ribu jiwa", "bobot": 25.0},
            {"kode": "C02", "nama": "Kepadatan Penduduk", "tipe": "Benefit", "satuan": "jiwa/km²", "bobot": 25.0},
            {"kode": "C03", "nama": "Akses Internet", "tipe": "Benefit", "satuan": "%", "bobot": 20.0},
            {"kode": "C04", "nama": "Kepemilikan Komputer", "tipe": "Benefit", "satuan": "%", "bobot": 15.0},
            {"kode": "C05", "nama": "Pertumbuhan Penduduk", "tipe": "Benefit", "satuan": "%/tahun", "bobot": 15.0},
        ]
    )

    df_supplier = pd.DataFrame(
        [
            {"kode": "A01", "nama": "Aceh", "kontak": "Region Sumbagut", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A02", "nama": "Sumatera Utara", "kontak": "Region Sumbagut", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A03", "nama": "Sumatera Barat", "kontak": "Region Sumbagteng", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A04", "nama": "Riau", "kontak": "Region Sumbagteng", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A05", "nama": "Jambi", "kontak": "Region Sumbagsel", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A06", "nama": "Sumatera Selatan", "kontak": "Region Sumbagsel", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A07", "nama": "Bengkulu", "kontak": "Region Sumbagsel", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A08", "nama": "Lampung", "kontak": "Region Sumbagsel", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A09", "nama": "Kep. Bangka Belitung", "kontak": "Region Sumbagsel", "keterangan": "Provinsi di Sumatera"},
            {"kode": "A10", "nama": "Kepulauan Riau", "kontak": "Region Sumbagteng", "keterangan": "Provinsi di Sumatera"},
        ]
    )

    df_penilaian = pd.DataFrame(
        {
            "C01": [5554.8, 15588.5, 5836.2, 6728.1, 3724.3, 8837.3, 2112.2, 9419.6, 1531.5, 2183.3],
            "C02": [98.0, 215.0, 139.0, 75.0, 76.0, 102.0, 105.0, 281.0, 92.0, 264.0],
            "C03": [88.95, 92.30, 91.89, 94.16, 90.59, 90.94, 90.62, 91.57, 92.14, 97.57],
            "C04": [15.49, 15.35, 20.48, 17.98, 17.60, 14.93, 19.79, 10.89, 19.29, 30.36],
            "C05": [1.39, 1.40, 1.43, 1.37, 1.30, 1.15, 1.32, 1.20, 1.36, 1.50],
        },
        index=["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10"],
    )
    df_penilaian.index.name = "kode_provinsi"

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
    df_template.index.name = "kode_provinsi"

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

    # Dukung kolom 'kode_provinsi', 'kode_supplier', maupun 'Kode'
    if "kode_provinsi" in df.columns:
        kolom_kode = "kode_provinsi"
    elif "kode_supplier" in df.columns:
        kolom_kode = "kode_supplier"
    elif "Kode" in df.columns:
        kolom_kode = "Kode"
    else:
        raise ValueError("File harus memiliki kolom 'kode_provinsi' atau 'Kode'.")

    df[kolom_kode] = df[kolom_kode].astype(str).str.strip()
    df = df.set_index(kolom_kode)

    # Petakan kolom kriteria (cocok persis atau diawali kode kriteria seperti 'C01_...')
    kolom_wajib = df_kriteria["kode"].tolist()
    mapping_kolom: dict[str, str] = {}
    for k in kolom_wajib:
        if k in df.columns:
            mapping_kolom[k] = k
        else:
            kandidat = [c for c in df.columns if str(c).strip().startswith(f"{k}_") or str(c).strip().startswith(f"{k} ")]
            if kandidat:
                mapping_kolom[k] = kandidat[0]
            else:
                raise ValueError(f"Kolom kriteria '{k}' tidak ditemukan pada file.")

    supplier_wajib = df_supplier["kode"].tolist()
    supplier_kurang = [s for s in supplier_wajib if s not in df.index]
    if supplier_kurang:
        raise ValueError(f"Kode provinsi berikut tidak ditemukan: {', '.join(supplier_kurang)}")

    df_hasil = df.loc[supplier_wajib, [mapping_kolom[k] for k in kolom_wajib]].copy()
    df_hasil.columns = kolom_wajib
    df_hasil = df_hasil.apply(pd.to_numeric, errors="coerce")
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
