"""Unit test untuk modul saw.py."""

import numpy as np
import pytest
from saw import hitung_saw


def test_saw_perhitungan_manual():
    """Verifikasi perhitungan manual SAW dengan 3 supplier dan 2 kriteria (Cost & Benefit)."""
    # A1: Harga=100, Kualitas=80
    # A2: Harga=200, Kualitas=100
    # A3: Harga=150, Kualitas=90
    matriks_x = [
        [100, 80],
        [200, 100],
        [150, 90],
    ]
    bobot = [0.4, 0.6]
    tipe = ["Cost", "Benefit"]
    supplier = ["A1", "A2", "A3"]

    hasil = hitung_saw(matriks_x, bobot, tipe, supplier)

    # Normalisasi Cost (min=100): [100/100=1.0, 100/200=0.5, 100/150=0.6667]
    # Normalisasi Benefit (max=100): [80/100=0.8, 100/100=1.0, 90/100=0.9]
    # V1 = 0.4*1.0 + 0.6*0.8 = 0.88
    # V2 = 0.4*0.5 + 0.6*1.0 = 0.80
    # V3 = 0.4*(2/3) + 0.6*0.9 = 0.266667 + 0.54 = 0.806667
    assert np.isclose(hasil["nilai_preferensi"][0], 0.88, atol=1e-6)
    assert np.isclose(hasil["nilai_preferensi"][1], 0.80, atol=1e-6)
    assert np.isclose(hasil["nilai_preferensi"][2], 0.80666667, atol=1e-6)

    assert hasil["ranking"][0]["supplier"] == "A1"
    assert hasil["ranking"][1]["supplier"] == "A3"
    assert hasil["ranking"][2]["supplier"] == "A2"


def test_saw_validasi_cost_nol_dan_negatif():
    """Kriteria Cost bernilai 0 atau nilai negatif harus memicu ValueError."""
    with pytest.raises(ValueError):
        hitung_saw([[0, 80], [100, 90]], [0.5, 0.5], ["Cost", "Benefit"])

    with pytest.raises(ValueError):
        hitung_saw([[100, -10], [200, 90]], [0.5, 0.5], ["Cost", "Benefit"])
