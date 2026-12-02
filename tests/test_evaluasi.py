"""Unit test untuk batas DTI dan parser rupiah."""

import unittest
from unittest.mock import patch

from evaluasi import hitung_skor_rasio_utang, pilih_skema_bunga_dan_angsuran
from utils import parse_persen_bulanan, parse_rupiah


class TestBatasDTI(unittest.TestCase):
    def test_dti_0(self):
        rasio, skor = hitung_skor_rasio_utang(10_000_000, 0)
        self.assertEqual(rasio, 0)
        self.assertEqual(skor, 30)

    def test_dti_di_bawah_30(self):
        _, skor = hitung_skor_rasio_utang(10_000_000, 2_000_000)
        self.assertEqual(skor, 30)

    def test_dti_30_persis(self):
        _, skor = hitung_skor_rasio_utang(10_000_000, 3_000_000)
        self.assertEqual(skor, 20)

    def test_dti_40(self):
        _, skor = hitung_skor_rasio_utang(10_000_000, 4_000_000)
        self.assertEqual(skor, 20)

    def test_dti_50_persis(self):
        _, skor = hitung_skor_rasio_utang(10_000_000, 5_000_000)
        self.assertEqual(skor, 20)

    def test_dti_di_atas_50(self):
        _, skor = hitung_skor_rasio_utang(10_000_000, 5_000_001)
        self.assertEqual(skor, 10)

    def test_pendapatan_nol_ditolak(self):
        with self.assertRaises(ValueError):
            hitung_skor_rasio_utang(0, 1_000_000)

    def test_cicilan_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            hitung_skor_rasio_utang(10_000_000, -1)


class TestParserRupiah(unittest.TestCase):
    def test_ribuan_titik(self):
        self.assertEqual(parse_rupiah("5.000.000"), 5_000_000)

    def test_koma_dibuang_sebagai_ribuan(self):
        self.assertEqual(parse_rupiah("2,5"), 25)

    def test_nol_diizinkan(self):
        self.assertEqual(parse_rupiah("0", allow_zero=True), 0)

    def test_nol_ditolak_saat_diminta(self):
        with self.assertRaises(ValueError):
            parse_rupiah("0", allow_zero=False)

    def test_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            parse_rupiah("")

    def test_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            parse_rupiah("-100")

    def test_huruf_ditolak(self):
        with self.assertRaises(ValueError):
            parse_rupiah("abc")


class TestPersenBulanan(unittest.TestCase):
    def test_bulat_7(self):
        self.assertEqual(parse_persen_bulanan("7"), 0.07)

    def test_bulat_20(self):
        self.assertEqual(parse_persen_bulanan("20"), 0.20)

    def test_batas_seratus_diterima(self):
        self.assertEqual(parse_persen_bulanan("100"), 1.0)

    def test_di_atas_seratus_ditolak(self):
        with self.assertRaises(ValueError):
            parse_persen_bulanan("101")

    def test_nol_diterima(self):
        self.assertEqual(parse_persen_bulanan("0"), 0.0)

    def test_desimal_ditolak(self):
        with self.assertRaises(ValueError):
            parse_persen_bulanan("7.5")

    def test_huruf_ditolak(self):
        with self.assertRaises(ValueError):
            parse_persen_bulanan("abc")

    def test_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            parse_persen_bulanan("-5")

    def test_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            parse_persen_bulanan("")


class TestSkemaBunga(unittest.TestCase):
    """Satu sumber bunga: preset ATAU manual, tidak keduanya."""

    def test_preset_tanpa_input_manual(self):
        with patch("builtins.input", side_effect=["3", "2"]), patch("builtins.print"):
            bunga, opsi = pilih_skema_bunga_dan_angsuran()
        self.assertEqual(bunga, 0.15)
        self.assertEqual(opsi, "mingguan")

    def test_kosong_meminta_bunga_manual(self):
        with patch("builtins.input", side_effect=["5", "7", "3"]), patch("builtins.print"):
            bunga, opsi = pilih_skema_bunga_dan_angsuran()
        self.assertEqual(bunga, 0.07)
        self.assertEqual(opsi, "bulanan")

    def test_input_kosong_meminta_bunga_manual(self):
        with patch("builtins.input", side_effect=["", "20", "1"]), patch("builtins.print"):
            bunga, opsi = pilih_skema_bunga_dan_angsuran()
        self.assertEqual(bunga, 0.20)
        self.assertEqual(opsi, "harian")

    def test_manual_invalid_diulang(self):
        with patch("builtins.input", side_effect=["5", "101", "7", "2"]), patch("builtins.print"):
            bunga, opsi = pilih_skema_bunga_dan_angsuran()
        self.assertEqual(bunga, 0.07)
        self.assertEqual(opsi, "mingguan")


if __name__ == "__main__":
    unittest.main()
