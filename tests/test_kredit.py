"""Unit test untuk batas logika di kredit.py."""

import unittest

from kredit import Kredit


def buat_kredit(
    total_skor=100,
    pendapatan=10_000_000,
    cicilan=0,
    permintaan=6_000_000,
    bunga=0.15,
    opsi="bulanan",
):
    """Buat objek Kredit dengan skor komponen yang valid."""
    return Kredit(
        nama_nasabah="Uji",
        pendapatan_bulanan=pendapatan,
        cicilan_bulanan=cicilan,
        permintaan_pinjaman=permintaan,
        bunga_bulanan=bunga,
        opsi_angsuran=opsi,
        riwayat_pembayaran=total_skor - 50,
        rasio_utang_persen=0,
        skor_rasio_utang=30,
        stabilitas_pekerjaan=15,
        validasi_kontak=5,
    )


class TestBatasSkor(unittest.TestCase):
    def test_skor_100_disetujui_penuh(self):
        hasil = buat_kredit(100).hitung_hasil()
        self.assertEqual(hasil["kategori"], "Sangat Layak")
        self.assertEqual(hasil["persentase"], 1.0)

    def test_skor_85_masuk_sangat_layak(self):
        hasil = buat_kredit(85).hitung_hasil()
        self.assertEqual(hasil["kategori"], "Sangat Layak")
        self.assertEqual(hasil["persentase"], 1.0)

    def test_skor_84_masuk_cukup_layak(self):
        hasil = buat_kredit(84).hitung_hasil()
        self.assertEqual(hasil["kategori"], "Cukup Layak")
        self.assertAlmostEqual(hasil["persentase"], 0.70)

    def test_skor_70_persentase_50(self):
        hasil = buat_kredit(70).hitung_hasil()
        self.assertEqual(hasil["kategori"], "Cukup Layak")
        self.assertAlmostEqual(hasil["persentase"], 0.50)

    def test_skor_69_ditolak(self):
        hasil = buat_kredit(69).hitung_hasil()
        self.assertEqual(hasil["kategori"], "Tidak Layak")
        self.assertEqual(hasil["pinjaman_final"], 0)


class TestKapasitas(unittest.TestCase):
    def test_batas_cicilan_40_persen(self):
        hasil = buat_kredit(100).hitung_hasil()
        self.assertEqual(hasil["batas_cicilan"], 4_000_000)

    def test_kapasitas_bunga_15(self):
        hasil = buat_kredit(100).hitung_hasil()
        self.assertEqual(hasil["maks_kemampuan"], 3_478_261)

    def test_kapasitas_bunga_20(self):
        hasil = buat_kredit(100, bunga=0.20).hitung_hasil()
        self.assertEqual(hasil["maks_kemampuan"], 3_333_333)

    def test_cicilan_persis_40_persen_tolak(self):
        hasil = buat_kredit(100, cicilan=4_000_000).hitung_hasil()
        self.assertTrue(hasil["keterbatasan_kapasitas"])
        self.assertEqual(hasil["pinjaman_final"], 0)

    def test_plafon_disesuaikan(self):
        hasil = buat_kredit(100, permintaan=10_000_000).hitung_hasil()
        self.assertTrue(hasil["alasan_kapasitas"])
        self.assertEqual(hasil["pinjaman_final"], 3_478_261)


class TestSimulasi(unittest.TestCase):
    def test_bunga_10_persen(self):
        hasil = buat_kredit(100, bunga=0.10).hitung_hasil()
        self.assertEqual(hasil["total_bunga"], 363_636)
        self.assertEqual(hasil["total_bayar"], 4_000_000)

    def test_dana_talangan_10_persen(self):
        hasil = buat_kredit(100).hitung_hasil()
        self.assertEqual(hasil["dana_talangan"], 347_826)

    def test_angsuran_harian(self):
        hasil = buat_kredit(100, opsi="harian").hitung_hasil()
        self.assertIn("/hari", hasil["label_angsuran"])

    def test_angsuran_mingguan(self):
        hasil = buat_kredit(100, opsi="mingguan").hitung_hasil()
        self.assertIn("/minggu", hasil["label_angsuran"])

    def test_angsuran_bulanan(self):
        hasil = buat_kredit(100, opsi="bulanan").hitung_hasil()
        self.assertIn("/bulan", hasil["label_angsuran"])


class TestParitasTeks(unittest.TestCase):
    def test_teks_cli_sesuai_dict(self):
        kredit = buat_kredit(100)
        hasil = kredit.hitung_hasil()
        teks = kredit.keputusan_pinjaman()
        self.assertIn(f"Rp{hasil['pinjaman_final']:,}", teks)
        self.assertIn(f"Rp{hasil['total_bayar']:,}", teks)
        self.assertIn(hasil["label_angsuran"], teks)


if __name__ == "__main__":
    unittest.main()
