"""Modul perhitungan metode Simple Additive Weighting (SAW)."""

from typing import Any
import numpy as np


def hitung_saw(
    matriks_keputusan: np.ndarray | list[list[float]],
    bobot: np.ndarray | list[float],
    tipe_kriteria: list[str],
    nama_supplier: list[str] | None = None,
) -> dict[str, Any]:
    """Menghitung normalisasi, nilai preferensi, dan ranking menggunakan metode SAW.

    Args:
        matriks_keputusan: Matriks X berukuran m (supplier) x n (kriteria).
        bobot: Vektor bobot kriteria sepanjang n (dari hasil AHP).
        tipe_kriteria: Daftar tipe tiap kriteria ('Benefit' atau 'Cost') sepanjang n.
        nama_supplier: Daftar nama/kode supplier sepanjang m (opsional).

    Returns:
        Dictionary berisi matriks keputusan (X), matriks ternormalisasi (R),
        matriks kontribusi (w * R), nilai preferensi (V), dan daftar ranking.

    Raises:
        ValueError: Jika dimensi tidak cocok, ada nilai negatif/kosong,
            nilai kriteria Cost <= 0, atau tipe kriteria tidak valid.
    """
    x = np.array(matriks_keputusan, dtype=float)
    w = np.array(bobot, dtype=float)

    if x.ndim != 2:
        raise ValueError("Matriks keputusan harus berupa tabel 2 dimensi (supplier x kriteria).")

    m, n = x.shape
    if m == 0 or n == 0:
        raise ValueError("Matriks keputusan tidak boleh kosong.")

    if len(w) != n:
        raise ValueError("Jumlah bobot harus sama dengan jumlah kriteria.")

    if len(tipe_kriteria) != n:
        raise ValueError("Jumlah tipe kriteria harus sama dengan jumlah kriteria.")

    if np.isnan(x).any() or np.isinf(x).any():
        raise ValueError("Matriks keputusan tidak boleh mengandung nilai kosong atau tak hingga.")

    if np.any(x < 0):
        raise ValueError("Nilai penilaian supplier tidak boleh negatif.")

    if np.isnan(w).any() or np.any(w < 0) or np.sum(w) <= 0:
        raise ValueError("Bobot kriteria tidak valid.")

    if nama_supplier is None:
        nama_supplier = [f"A{i + 1}" for i in range(m)]
    elif len(nama_supplier) != m:
        raise ValueError("Jumlah nama supplier tidak sesuai dengan jumlah baris matriks.")

    # Normalisasi matriks keputusan (R)
    r = np.zeros_like(x, dtype=float)
    for j in range(n):
        tipe = tipe_kriteria[j].strip().lower()
        kolom = x[:, j]

        if tipe == "benefit":
            nilai_max = np.max(kolom)
            if nilai_max <= 0:
                raise ValueError(
                    f"Nilai maksimum pada kriteria Benefit ke-{j + 1} adalah 0 (pembagian nol)."
                )
            r[:, j] = kolom / nilai_max
        elif tipe == "cost":
            if np.any(kolom <= 0):
                raise ValueError(
                    f"Kriteria Cost ke-{j + 1} tidak boleh bernilai 0 atau negatif."
                )
            nilai_min = np.min(kolom)
            r[:, j] = nilai_min / kolom
        else:
            raise ValueError(f"Tipe kriteria tidak dikenali: '{tipe_kriteria[j]}'. Gunakan 'Benefit' atau 'Cost'.")

    # Matriks kontribusi terbobot (w_j * r_ij) dan nilai preferensi (V_i)
    matriks_kontribusi = r * w
    nilai_preferensi = np.sum(matriks_kontribusi, axis=1)

    # Urutkan ranking dari nilai preferensi tertinggi
    urutan_idx = np.argsort(-nilai_preferensi, kind="stable")
    ranking: list[dict[str, Any]] = []
    for peringkat, idx in enumerate(urutan_idx, start=1):
        ranking.append(
            {
                "peringkat": peringkat,
                "index": int(idx),
                "supplier": nama_supplier[idx],
                "nilai_preferensi": float(nilai_preferensi[idx]),
                "kontribusi": matriks_kontribusi[idx].tolist(),
            }
        )

    return {
        "matriks_keputusan": x,
        "matriks_normalisasi": r,
        "matriks_kontribusi": matriks_kontribusi,
        "bobot": w,
        "nilai_preferensi": nilai_preferensi,
        "ranking": ranking,
    }
