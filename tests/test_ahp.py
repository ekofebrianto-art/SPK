"""Unit test untuk modul ahp.py."""

import numpy as np
import pytest
from ahp import hitung_ahp


def test_ahp_matriks_identitas_konsisten():
    """Matriks identitas 3x3 harus menghasilkan bobot sama rata dan CR = 0."""
    matriks = [
        [1, 1, 1],
        [1, 1, 1],
        [1, 1, 1],
    ]
    hasil = hitung_ahp(matriks, ["C1", "C2", "C3"])

    assert np.allclose(hasil["bobot"], [1 / 3, 1 / 3, 1 / 3], atol=1e-6)
    assert np.isclose(hasil["lambda_max"], 3.0, atol=1e-6)
    assert np.isclose(hasil["ci"], 0.0, atol=1e-6)
    assert np.isclose(hasil["cr"], 0.0, atol=1e-6)
    assert hasil["konsisten"] is True


def test_ahp_5_kriteria_konsisten():
    """Uji matriks 5x5 yang konsisten (CR <= 0.1)."""
    matriks = [
        [1, 0.5, 1, 2, 3],
        [2, 1, 2, 3, 4],
        [1, 0.5, 1, 2, 3],
        [0.5, 1 / 3, 0.5, 1, 2],
        [1 / 3, 0.25, 1 / 3, 0.5, 1],
    ]
    hasil = hitung_ahp(matriks, ["C1", "C2", "C3", "C4", "C5"])

    assert np.isclose(np.sum(hasil["bobot"]), 1.0, atol=1e-6)
    assert hasil["cr"] <= 0.1
    assert hasil["konsisten"] is True
    # C2 paling penting
    assert np.argmax(hasil["bobot"]) == 1


def test_ahp_matriks_tidak_konsisten():
    """Matriks dengan kontradiksi ekstrem harus terdeteksi tidak konsisten (CR > 0.1)."""
    matriks = [
        [1, 9, 1 / 9],
        [1 / 9, 1, 9],
        [9, 1 / 9, 1],
    ]
    hasil = hitung_ahp(matriks, ["C1", "C2", "C3"])

    assert hasil["cr"] > 0.1
    assert hasil["konsisten"] is False
    assert len(hasil["pasangan_inkonsisten"]) == 3


def test_ahp_validasi_error():
    """Pastikan input tidak valid memicu ValueError."""
    with pytest.raises(ValueError):
        hitung_ahp([[1, 1], [1, 1]])  # n < 3

    with pytest.raises(ValueError):
        hitung_ahp([[1, 2, 3], [0.5, 1, 0]])  # bukan persegi & ada 0
