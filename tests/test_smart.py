"""Unit test untuk modul smart.py."""

import numpy as np
import pytest
from smart import hitung_smart, normalisasi_bobot


def test_normalisasi_bobot():
    """Bobot mentah [20, 30, 50] harus menjadi [0.2, 0.3, 0.5]."""
    w = normalisasi_bobot([20, 30, 50])
    assert np.allclose(w, [0.2, 0.3, 0.5], atol=1e-6)
    assert np.isclose(np.sum(w), 1.0, atol=1e-6)


def test_smart_perhitungan_manual():
    """Verifikasi perhitungan manual SMART dengan 3 supplier dan 2 kriteria (Cost & Benefit)."""
    # A1: Harga=100, Kualitas=80
    # A2: Harga=200, Kualitas=100
    # A3: Harga=150, Kualitas=90
    matriks_x = [
        [100, 80],
        [200, 100],
        [150, 90],
    ]
    bobot_mentah = [40, 60]  # w = [0.4, 0.6]
    tipe = ["Cost", "Benefit"]
    supplier = ["A1", "A2", "A3"]

    hasil = hitung_smart(matriks_x, bobot_mentah, tipe, supplier)

    # Cost (min=100, max=200): u1=(200-100)/100=1.0, u2=0.0, u3=0.5
    # Benefit (min=80, max=100): u1=0.0, u2=1.0, u3=0.5
    # V1 = 0.4*1.0 + 0.6*0.0 = 0.40
    # V2 = 0.4*0.0 + 0.6*1.0 = 0.60
    # V3 = 0.4*0.5 + 0.6*0.5 = 0.50
    assert np.isclose(hasil["nilai_akhir"][0], 0.40, atol=1e-6)
    assert np.isclose(hasil["nilai_akhir"][1], 0.60, atol=1e-6)
    assert np.isclose(hasil["nilai_akhir"][2], 0.50, atol=1e-6)

    assert hasil["ranking"][0]["supplier"] == "A2"
    assert hasil["ranking"][1]["supplier"] == "A3"
    assert hasil["ranking"][2]["supplier"] == "A1"


def test_smart_validasi_error():
    """Pastikan input tidak valid memicu ValueError."""
    with pytest.raises(ValueError):
        normalisasi_bobot([0, 50])

    with pytest.raises(ValueError):
        hitung_smart([[100, -10], [200, 90]], [50, 50], ["Cost", "Benefit"])
