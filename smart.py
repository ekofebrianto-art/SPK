"""Modul perhitungan metode Simple Multi-Attribute Rating Technique (SMART)."""

from typing import Any
import numpy as np


def normalisasi_bobot(bobot_mentah: np.ndarray | list[float]) -> np.ndarray:
    """Menormalisasi bobot mentah kriteria sehingga totalnya sama dengan 1.0.

    Args:
        bobot_mentah: Daftar bobot kepentingan mentah tiap kriteria (nilai > 0).

    Returns:
        Array bobot ternormalisasi (w_j).

    Raises:
        ValueError: Jika bobot kosong, mengandung nilai <= 0, atau NaN.
    """
    w = np.array(bobot_mentah, dtype=float)
    if w.ndim != 1 or len(w) == 0:
        raise ValueError("Bobot kriteria tidak boleh kosong.")
    if np.isnan(w).any() or np.isinf(w).any():
        raise ValueError("Bobot kriteria tidak boleh kosong atau tak hingga.")
    if np.any(w <= 0):
        raise ValueError("Semua bobot kriteria harus lebih besar dari 0.")

    return w / np.sum(w)


def hitung_smart(
    matriks_keputusan: np.ndarray | list[list[float]],
    bobot_mentah: np.ndarray | list[float],
    tipe_kriteria: list[str],
    nama_supplier: list[str] | None = None,
) -> dict[str, Any]:
    """Menghitung normalisasi bobot, nilai utilitas, nilai akhir, dan ranking metode SMART.

    Args:
        matriks_keputusan: Matriks X berukuran m (supplier) x n (kriteria).
        bobot_mentah: Vektor bobot kepentingan mentah sepanjang n.
        tipe_kriteria: Daftar tipe tiap kriteria ('Benefit' atau 'Cost') sepanjang n.
        nama_supplier: Daftar nama/kode supplier sepanjang m (opsional).

    Returns:
        Dictionary berisi matriks keputusan (X), bobot mentah, bobot ternormalisasi (w),
        nilai min & max per kriteria, matriks utilitas (U), matriks kontribusi (w * U),
        nilai akhir (V), dan daftar ranking.

    Raises:
        ValueError: Jika dimensi tidak cocok, ada nilai negatif/kosong,
            atau tipe kriteria tidak valid.
    """
    x = np.array(matriks_keputusan, dtype=float)
    if x.ndim != 2:
        raise ValueError("Matriks keputusan harus berupa tabel 2 dimensi (supplier x kriteria).")

    m, n = x.shape
    if m == 0 or n == 0:
        raise ValueError("Matriks keputusan tidak boleh kosong.")

    if len(bobot_mentah) != n:
        raise ValueError("Jumlah bobot harus sama dengan jumlah kriteria.")

    if len(tipe_kriteria) != n:
        raise ValueError("Jumlah tipe kriteria harus sama dengan jumlah kriteria.")

    if np.isnan(x).any() or np.isinf(x).any():
        raise ValueError("Matriks keputusan tidak boleh mengandung nilai kosong atau tak hingga.")

    if np.any(x < 0):
        raise ValueError("Nilai penilaian supplier tidak boleh negatif.")

    if nama_supplier is None:
        nama_supplier = [f"A{i + 1}" for i in range(m)]
    elif len(nama_supplier) != m:
        raise ValueError("Jumlah nama supplier tidak sesuai dengan jumlah baris matriks.")

    w = normalisasi_bobot(bobot_mentah)

    # Hitung matriks utilitas (U)
    u = np.zeros_like(x, dtype=float)
    nilai_min_list: list[float] = []
    nilai_max_list: list[float] = []

    for j in range(n):
        tipe = tipe_kriteria[j].strip().lower()
        kolom = x[:, j]
        c_min = float(np.min(kolom))
        c_max = float(np.max(kolom))
        nilai_min_list.append(c_min)
        nilai_max_list.append(c_max)
        rentang = c_max - c_min

        if rentang == 0:
            u[:, j] = 1.0
        elif tipe == "benefit":
            u[:, j] = (kolom - c_min) / rentang
        elif tipe == "cost":
            u[:, j] = (c_max - kolom) / rentang
        else:
            raise ValueError(
                f"Tipe kriteria tidak dikenali: '{tipe_kriteria[j]}'. Gunakan 'Benefit' atau 'Cost'."
            )

    matriks_kontribusi = u * w
    nilai_akhir = np.sum(matriks_kontribusi, axis=1)

    urutan_idx = np.argsort(-nilai_akhir, kind="stable")
    ranking: list[dict[str, Any]] = []
    for peringkat, idx in enumerate(urutan_idx, start=1):
        ranking.append(
            {
                "peringkat": peringkat,
                "index": int(idx),
                "supplier": nama_supplier[idx],
                "nilai_akhir": float(nilai_akhir[idx]),
                "kontribusi": matriks_kontribusi[idx].tolist(),
            }
        )

    return {
        "matriks_keputusan": x,
        "bobot_mentah": np.array(bobot_mentah, dtype=float),
        "bobot_normalisasi": w,
        "nilai_min": nilai_min_list,
        "nilai_max": nilai_max_list,
        "matriks_utilitas": u,
        "matriks_kontribusi": matriks_kontribusi,
        "nilai_akhir": nilai_akhir,
        "ranking": ranking,
    }
