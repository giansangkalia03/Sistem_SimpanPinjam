class Kredit:
    """Merepresentasikan penilaian kelayakan kredit dan simulasi pinjaman nasabah."""

    def __init__(
        self,
        nama_nasabah,
        pendapatan_bulanan,
        cicilan_bulanan,
        permintaan_pinjaman,
        bunga_bulanan,
        opsi_angsuran,
        riwayat_pembayaran,
        rasio_utang_persen,
        skor_rasio_utang,
        stabilitas_pekerjaan,
        validasi_kontak,
    ):
        self.nama_nasabah = nama_nasabah
        self.pendapatan_bulanan = pendapatan_bulanan
        self.cicilan_bulanan = cicilan_bulanan
        self.permintaan_pinjaman = permintaan_pinjaman
        self.bunga_bulanan = bunga_bulanan
        self.opsi_angsuran = opsi_angsuran
        self.riwayat_pembayaran = riwayat_pembayaran
        self.rasio_utang_persen = rasio_utang_persen
        self.skor_rasio_utang = skor_rasio_utang
        self.stabilitas_pekerjaan = stabilitas_pekerjaan
        self.validasi_kontak = validasi_kontak

    def hitung_skor(self):
        """Menghitung total skor kredit (skala 0-100) dari 4 faktor utama."""
        return (
            self.riwayat_pembayaran
            + self.skor_rasio_utang
            + self.stabilitas_pekerjaan
            + self.validasi_kontak
        )

    def batas_cicilan_maksimal(self):
        """Menghitung batas cicilan aman maksimal 40% dari pendapatan bulanan."""
        return round(self.pendapatan_bulanan * 0.40)

    def pinjaman_maksimal_kemampuan(self):
        """Menghitung modal pinjaman maksimal agar cicilan total <= 40% pendapatan."""
        sisa_kapasitas_cicilan = max(0, self.batas_cicilan_maksimal() - self.cicilan_bulanan)
        return round(sisa_kapasitas_cicilan / (1 + self.bunga_bulanan))

    def _format_angsuran(self, total_bayar):
        """Memformat estimasi angsuran sesuai pilihan harian, mingguan, atau bulanan."""
        if self.opsi_angsuran == "harian":
            return f"Rp{round(total_bayar / 30):,}/hari (30 hari)"
        if self.opsi_angsuran == "mingguan":
            return f"Rp{round(total_bayar / 4):,}/minggu (4 minggu)"
        return f"Rp{total_bayar:,}/bulan (1 bulan)"

    def hitung_hasil(self):
        """Mengembalikan keputusan sebagai dict. Satu-satunya sumber logika keputusan."""
        skor = self.hitung_skor()
        maks_kemampuan = self.pinjaman_maksimal_kemampuan()
        batas_cicilan = self.batas_cicilan_maksimal()

        if skor >= 85:
            kategori = "Sangat Layak"
            persentase = 1.0
            status = "Pinjaman penuh disetujui (100% dari permintaan)"
        elif 70 <= skor < 85:
            kategori = "Cukup Layak"
            persentase = 0.50 + ((skor - 70) / 14) * 0.20
            status = f"Pinjaman terbatas disetujui ({persentase * 100:.1f}% dari permintaan)"
        else:
            return {
                "skor": skor,
                "kategori": "Tidak Layak",
                "status": "Pinjaman ditolak",
                "persentase": 0.0,
                "pinjaman_skor": 0,
                "pinjaman_final": 0,
                "maks_kemampuan": maks_kemampuan,
                "batas_cicilan": batas_cicilan,
                "total_bunga": 0,
                "total_bayar": 0,
                "dana_talangan": 0,
                "label_angsuran": "Rp0",
                "cicilan_baru_bulanan": 0,
                "alasan_kapasitas": False,
                "keterbatasan_kapasitas": False,
            }

        pinjaman_skor = round(self.permintaan_pinjaman * persentase)
        pinjaman_final = min(pinjaman_skor, maks_kemampuan)

        if pinjaman_final <= 0:
            return {
                "skor": skor,
                "kategori": kategori,
                "status": "Kapasitas cicilan tidak mencukupi",
                "persentase": persentase,
                "pinjaman_skor": pinjaman_skor,
                "pinjaman_final": 0,
                "maks_kemampuan": maks_kemampuan,
                "batas_cicilan": batas_cicilan,
                "total_bunga": 0,
                "total_bayar": 0,
                "dana_talangan": 0,
                "label_angsuran": "Rp0",
                "cicilan_baru_bulanan": 0,
                "alasan_kapasitas": False,
                "keterbatasan_kapasitas": True,
            }

        total_bunga = round(pinjaman_final * self.bunga_bulanan)
        total_bayar = pinjaman_final + total_bunga
        dana_talangan = round(pinjaman_final * 0.10)

        return {
            "skor": skor,
            "kategori": kategori,
            "status": status,
            "persentase": persentase,
            "pinjaman_skor": pinjaman_skor,
            "pinjaman_final": pinjaman_final,
            "maks_kemampuan": maks_kemampuan,
            "batas_cicilan": batas_cicilan,
            "total_bunga": total_bunga,
            "total_bayar": total_bayar,
            "dana_talangan": dana_talangan,
            "label_angsuran": self._format_angsuran(total_bayar),
            "cicilan_baru_bulanan": total_bayar,
            "alasan_kapasitas": pinjaman_skor > maks_kemampuan,
            "keterbatasan_kapasitas": False,
        }

    def keputusan_pinjaman(self):
        """Memformat hasil hitung_hasil() menjadi teks untuk CLI."""
        hasil = self.hitung_hasil()
        skor = hasil["skor"]

        if hasil["kategori"] == "Tidak Layak":
            return (
                f"Total Skor: {skor:.2f}/100 (Tidak Layak) -> Pinjaman ditolak.\n"
                f"Jumlah pinjaman disetujui: Rp0"
            )

        if hasil["keterbatasan_kapasitas"]:
            return (
                f"Total Skor: {skor:.2f}/100 ({hasil['kategori']}) -> Namun cicilan eksisting sudah mencapai/melebihi "
                f"batas aman 40% pendapatan (Rp{hasil['batas_cicilan']:,}).\n"
                f"Jumlah pinjaman disetujui: Rp0"
            )

        catatan_kapasitas = ""
        if hasil["alasan_kapasitas"]:
            catatan_kapasitas = (
                f"\nCatatan DTI: Plafon disesuaikan dari Rp{hasil['pinjaman_skor']:,} menjadi "
                f"Rp{hasil['pinjaman_final']:,} agar total cicilan tidak melebihi 40% pendapatan."
            )

        return (
            f"Total Skor: {skor:.2f}/100 ({hasil['kategori']}) -> {hasil['status']}.{catatan_kapasitas}\n"
            f"- Jumlah Pinjaman Disetujui : Rp{hasil['pinjaman_final']:,}\n"
            f"- Bunga ({self.bunga_bulanan * 100:.0f}%/bulan)          : Rp{hasil['total_bunga']:,}\n"
            f"- Total Pengembalian         : Rp{hasil['total_bayar']:,}\n"
            f"- Estimasi Angsuran          : {hasil['label_angsuran']}\n"
            f"- Dana Talangan/Jaminan (10%): Rp{hasil['dana_talangan']:,}"
        )

    def ringkasan_data(self):
        """Menampilkan ringkasan profil finansial dan skor per faktor nasabah."""
        return (
            f"Data Nasabah: {self.nama_nasabah}\n"
            f"- Pendapatan Bulanan      : Rp{self.pendapatan_bulanan:,}\n"
            f"- Cicilan Utang Eksisting : Rp{self.cicilan_bulanan:,} "
            f"(Rasio Utang: {self.rasio_utang_persen:.1f}%)\n"
            f"- Batas Cicilan Aman (40%): Rp{self.batas_cicilan_maksimal():,}\n"
            f"- Permintaan Pinjaman     : Rp{self.permintaan_pinjaman:,}\n"
            f"Rincian Skor:\n"
            f"- Riwayat Pembayaran      : {self.riwayat_pembayaran}/50\n"
            f"- Rasio Utang (DTI)       : {self.skor_rasio_utang}/30\n"
            f"- Stabilitas Pekerjaan    : {self.stabilitas_pekerjaan}/15\n"
            f"- Validasi Kontak         : {self.validasi_kontak}/5\n"
        )
