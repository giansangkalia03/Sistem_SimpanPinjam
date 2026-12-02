from kredit import Kredit
from utils import input_angka_valid, parse_persen_bulanan, pilih_opsi


def evaluasi_riwayat_pembayaran():
    return pilih_opsi(
        "Evaluasi Riwayat Pembayaran (Bobot 50%):",
        [
            "1. Tidak pernah menunggak -> 50 poin",
            "2. Pernah terlambat 1-2 kali -> 30 poin",
            "3. Sering menunggak -> 10 poin",
        ],
        {"1": 50, "2": 30, "3": 10},
    )


def hitung_skor_rasio_utang(pendapatan_bulanan, cicilan_bulanan):
    """Menghitung rasio utang = (cicilan / pendapatan) * 100% dan mengonversi ke skor."""
    if pendapatan_bulanan <= 0:
        raise ValueError("Pendapatan bulanan harus lebih besar dari 0.")
    if cicilan_bulanan < 0:
        raise ValueError("Cicilan bulanan tidak boleh negatif.")
    rasio = (cicilan_bulanan / pendapatan_bulanan) * 100
    if rasio < 30:
        skor = 30
    elif 30 <= rasio <= 50:
        skor = 20
    else:
        skor = 10
    return rasio, skor


def evaluasi_stabilitas_pekerjaan():
    return pilih_opsi(
        "Evaluasi Stabilitas Pekerjaan (Bobot 15%):",
        [
            "1. Pekerjaan tetap/usaha stabil >2 tahun -> 15 poin",
            "2. Pekerjaan kontrak/usaha baru -> 10 poin",
            "3. Tidak ada penghasilan tetap -> 5 poin",
        ],
        {"1": 15, "2": 10, "3": 5},
    )


def evaluasi_validasi_kontak():
    return pilih_opsi(
        "Evaluasi Validasi Kontak (Bobot 5%):",
        [
            "1. Semua kontak valid dan mendukung -> 5 poin",
            "2. Kontak valid tetapi tidak mendukung -> 3 poin",
            "3. Kontak tidak valid atau sulit dihubungi -> 0 poin",
        ],
        {"1": 5, "2": 3, "3": 0},
    )


def pilih_skema_bunga_dan_angsuran():
    print("\nSkema Bunga Bulanan:")
    print("1. Bunga 5% per bulan")
    print("2. Bunga 10% per bulan")
    print("3. Bunga 15% per bulan (Standar)")
    print("4. Bunga 20% per bulan")
    print("5. Kosong - isi bunga manual 0-100")
    bunga_map = {"1": 0.05, "2": 0.10, "3": 0.15, "4": 0.20}
    while True:
        pilihan_bunga = input("Pilih bunga (1/2/3/4/5): ").strip()
        if pilihan_bunga in bunga_map:
            bunga = bunga_map[pilihan_bunga]
            break
        if pilihan_bunga in ("5", "", "m", "manual"):
            while True:
                manual = input("Bunga manual (bilangan bulat 0-100): ").strip()
                try:
                    bunga = parse_persen_bulanan(manual, "Bunga manual")
                    break
                except ValueError as err:
                    print(str(err))
            break
        print("Pilihan tidak valid. Pilih 1/2/3/4/5.")

    print("\nOpsi Pembayaran Angsuran:")
    print("1. Harian - 30 kali bayar")
    print("2. Mingguan - 4 kali bayar")
    print("3. Bulanan - 1 kali bayar")
    pilihan_angsuran = input("Pilih opsi angsuran (1/2/3, default 2): ").strip()
    opsi_map = {"1": "harian", "2": "mingguan", "3": "bulanan"}
    return bunga, opsi_map.get(pilihan_angsuran, "mingguan")


def input_data_kredit():
    """Mengumpulkan seluruh data nasabah dan mengembalikan objek Kredit."""
    print("\n=== Masukkan Data untuk Penilaian Kredit Nasabah ===")
    nama = input("Nama lengkap nasabah: ").strip() or "Tanpa Nama"
    pendapatan = round(input_angka_valid("Pendapatan bulanan (Rp): ", min_val=0, allow_zero=False))
    cicilan = round(input_angka_valid("Total cicilan utang bulanan saat ini (Rp): ", min_val=0))
    permintaan = round(input_angka_valid("Jumlah pinjaman yang diajukan (Rp): ", min_val=0, allow_zero=False))

    bunga, opsi_angsuran = pilih_skema_bunga_dan_angsuran()
    riwayat_pembayaran = evaluasi_riwayat_pembayaran()
    rasio_persen, skor_rasio = hitung_skor_rasio_utang(pendapatan, cicilan)
    stabilitas_pekerjaan = evaluasi_stabilitas_pekerjaan()
    validasi_kontak = evaluasi_validasi_kontak()

    return Kredit(
        nama_nasabah=nama,
        pendapatan_bulanan=pendapatan,
        cicilan_bulanan=cicilan,
        permintaan_pinjaman=permintaan,
        bunga_bulanan=bunga,
        opsi_angsuran=opsi_angsuran,
        riwayat_pembayaran=riwayat_pembayaran,
        rasio_utang_persen=rasio_persen,
        skor_rasio_utang=skor_rasio,
        stabilitas_pekerjaan=stabilitas_pekerjaan,
        validasi_kontak=validasi_kontak,
    )
