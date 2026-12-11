"""Modul perhitungan metode Analytical Hierarchy Process (AHP)."""

from typing import Any
import numpy as np

# Tabel Random Index (RI) Saaty untuk n = 1 sampai 10
RANDOM_INDEX: dict[int, float] = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}


def hitung_ahp(
    matriks: np.ndarray | list[list[float]],
    nama_kriteria: list[str] | None = None,
) -> dict[str, Any]:
    """Menghitung bobot prioritas dan rasio konsistensi (CR) menggunakan metode AHP.

    Args:
        matriks: Matriks perbandingan berpasangan berukuran n x n.
        nama_kriteria: Daftar nama/kode kriteria (opsional).

    Returns:
        Dictionary berisi matriks awal, jumlah kolom, matriks ternormalisasi,
        bobot prioritas, lambda_max, CI, RI, CR, status konsistensi,
        serta daftar pasangan kriteria paling tidak konsisten.

    Raises:
        ValueError: Jika matriks tidak valid (bukan persegi, n < 3 atau n > 10,
            atau mengandung nilai <= 0 / NaN).
    """
    arr = np.array(matriks, dtype=float)

    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise ValueError("Matriks perbandingan harus berbentuk persegi (n x n).")

    n = arr.shape[0]
    if n < 3 or n > 10:
        raise ValueError("Jumlah kriteria harus antara 3 sampai 10.")

    if np.isnan(arr).any() or np.isinf(arr).any():
        raise ValueError("Matriks perbandingan tidak boleh kosong atau tak hingga.")

    if np.any(arr <= 0):
        raise ValueError("Semua nilai pada matriks perbandingan harus lebih besar dari 0.")

    if nama_kriteria is None:
        nama_kriteria = [f"C{i + 1}" for i in range(n)]
    elif len(nama_kriteria) != n:
        raise ValueError("Jumlah nama kriteria tidak sesuai dengan ukuran matriks.")

    # 1. Jumlah tiap kolom
    jumlah_kolom = np.sum(arr, axis=0)

    # 2. Matriks ternormalisasi
    matriks_normalisasi = arr / jumlah_kolom

    # 3. Bobot prioritas (rata-rata tiap baris)
    bobot = np.mean(matriks_normalisasi, axis=1)

    # 4. Vektor jumlah tertimbang (A * w) dan lambda_max
    vektor_tertimbang = arr @ bobot
    lambda_max = float(np.mean(vektor_tertimbang / bobot))

    # 5. Consistency Index (CI) & Consistency Ratio (CR)
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RANDOM_INDEX[n]
    cr = ci / ri if ri > 0 else 0.0
    konsisten = bool(cr <= 0.1)

    # 6. Identifikasi pasangan kriteria yang paling berkontribusi pada ketidakkonsistenan
    pasangan_inkonsisten: list[dict[str, Any]] = []
    for i in range(n):
        for j in range(i + 1, n):
            rasio_ideal = bobot[i] / bobot[j]
            nilai_input = arr[i, j]
            deviasi_rasio = max(nilai_input / rasio_ideal, rasio_ideal / nilai_input)
            pasangan_inkonsisten.append(
                {
                    "kriteria_1": nama_kriteria[i],
                    "kriteria_2": nama_kriteria[j],
                    "nilai_input": float(nilai_input),
                    "nilai_ideal": float(rasio_ideal),
                    "deviasi_rasio": float(deviasi_rasio),
                }
            )

    pasangan_inkonsisten.sort(key=lambda x: x["deviasi_rasio"], reverse=True)

    return {
        "n": n,
        "nama_kriteria": nama_kriteria,
        "matriks_perbandingan": arr,
        "jumlah_kolom": jumlah_kolom,
        "matriks_normalisasi": matriks_normalisasi,
        "bobot": bobot,
        "vektor_tertimbang": vektor_tertimbang,
        "lambda_max": lambda_max,
        "ci": float(ci),
        "ri": float(ri),
        "cr": float(cr),
        "konsisten": konsisten,
        "pasangan_inkonsisten": pasangan_inkonsisten,
    }
