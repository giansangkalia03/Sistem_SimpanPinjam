# Product Requirements Document (PRD)

## 1. Identitas Produk

| Field | Nilai |
| :--- | :--- |
| Nama | Sistem Penilaian Kredit & Simulasi Pinjaman Modal |
| Singkatan | Sistem Simpan Pinjam |
| Tipe | Aplikasi desktop lokal |
| Platform | Windows 10 / 11 |
| Status | Prototipe fungsi lengkap |
| Versi dokumen | 1.0 |
| Tanggal | 2026-12-01 |

## 2. Visi

Membantu pengelola pinjaman modal melakukan screening kredit secara cepat, objektif, dan konsisten tanpa bergantung pada penilaian subjektif atau perhitungan manual.

## 3. Masalah yang Dipecahkan

- Penilaian kelayakan nasabah masih subjektif dan tidak seragam antar petugas.
- Perhitungan rasio utang dan batas cicilan rentan salah jika manual.
- Tidak ada simulasi angsuran yang langsung bisa ditunjukkan ke nasabah.
- Dokumentasi proses tidak tersedia dalam satu tempat yang jelas.

## 4. Tujuan

| ID | Tujuan | Ukuran keberhasilan |
| :--- | :--- | :--- |
| G1 | Skor kredit 0-100 dari 4 faktor berbobot. | Total bobot tepat 100. |
| G2 | Hitung DTI otomatis dari pendapatan dan cicilan. | Rumus `(cicilan / pendapatan) * 100`. |
| G3 | Batasi pinjaman agar cicilan total tidak melebihi 40% pendapatan. | `pinjaman <= kapasitas`. |
| G4 | Simulasikan bunga, angsuran, dan dana talangan 10%. | Angka tampil di hasil. |
| G5 | Sediakan dua antarmuka: GUI dan CLI. | Keduanya bisa dijalankan. |
| G6 | Dokumentasi bisa diverifikasi otomatis. | `verify_links.py` lulus. |

## 5. Non-Tujuan

- Menyimpan data nasabah ke database atau disk.
- Terhubung ke BI Checking atau API eksternal.
- Autentikasi pengguna dan multi-user.
- Pemrosesan pembayaran atau transaksi nyata.
- Deploy web atau mobile.

Data nasabah hanya hidup selama sesi aplikasi berjalan.

## 6. Pengguna

| Peran | Kebutuhan |
| :--- | :--- |
| Petugas pinjaman | Input data, lihat keputusan, jelaskan ke nasabah. |
| Pengelola | Paham dasar keputusan dan batas aman. |
| Developer | Menjaga konsistensi kode, dokumentasi, dan pengujian. |

## 7. Ruang Lingkup Fungsional

### 7.1 Input Nasabah

- Nama nasabah, opsional, default `Tanpa Nama`.
- Pendapatan bulanan, wajib lebih dari 0.
- Cicilan utang bulanan eksisting, boleh 0.
- Permintaan pinjaman, wajib lebih dari 0.
- Bunga bulanan: pilih preset 5%, 10%, 15%, atau 20%, **atau** kosongkan dropdown lalu isi bunga manual bilangan bulat 0-100, misal 7 → 0.07. Keduanya tidak dipakai bersamaan: saat preset dipilih, kolom manual dikosongkan dan dinonaktifkan. Desimal dan nilai di atas 100 ditolak.
- Opsi angsuran: harian (30 kali bayar), mingguan default (4 kali bayar), atau bulanan (1 kali bayar).
- Riwayat pembayaran: 50, 30, atau 10 poin.
- Stabilitas pekerjaan: 15, 10, atau 5 poin.
- Validasi kontak: 5, 3, atau 0 poin.
- Skor rasio utang dihitung otomatis: 30, 20, atau 10 poin.

Validasi input ada di `utils.py`. Input numerik menerima titik atau koma sebagai pemisah ribuan.

### 7.2 Aturan Skoring

| Faktor | Bobot | Kategori |
| :--- | :--- | :--- |
| Riwayat pembayaran | 50 | 50 / 30 / 10 |
| Rasio utang (DTI) | 30 | 30 / 20 / 10 |
| Stabilitas pekerjaan | 15 | 15 / 10 / 5 |
| Validasi kontak | 5 | 5 / 3 / 0 |

DTI: kurang dari 30% = 30, 30-50% = 20, lebih dari 50% = 10.

### 7.3 Aturan Keputusan

| Skor | Kategori | Persentase permintaan |
| :--- | :--- | :--- |
| `skor >= 85` | Sangat Layak | 100% |
| `70 <= skor < 85` | Cukup Layak | `0.50 + ((skor - 70) / 14) * 0.20` |
| `skor < 70` | Tidak Layak | 0 |

### 7.4 Aturan Kapasitas

- Batas cicilan aman = `round(pendapatan * 0.40)`.
- Sisa kapasitas = `max(0, batas cicilan aman - cicilan eksisting)`.
- Pinjaman maksimal = `round(sisa kapasitas / (1 + bunga_bulanan))`.
- Pinjaman final = `min(permintaan * persentase skor, pinjaman maksimal)`.
- Jika pinjaman final `<= 0`, hasil ditolak dengan catatan kapasitas.

### 7.5 Simulasi

- Total bunga = `round(pinjaman_final * bunga_bulanan)`.
- Total pengembalian = `pinjaman_final + total bunga`.
- Dana talangan = `round(pinjaman_final * 0.10)`.
- Angsuran harian = `total / 30`, mingguan = `total / 4`, bulanan = `total`.

### 7.6 Antarmuka

GUI (`ui_app.py`):

- Form nasabah dengan placeholder.
- Kartu metrik: pinjaman disetujui, cicilan, total pengembalian, dana talangan.
- Grafik pembagian gaji dan batas aman 40%.
- Grafik batang penilaian 4 aspek.
- Penjelasan keputusan dalam bahasa sederhana.

CLI (`test1.py --cli`):

- Input berurutan lewat terminal.
- Cetak ringkasan data dan keputusan.
- Loop untuk nasabah berikutnya sampai user memilih `n`.

## 8. Requirements Non-Fungsional

| ID | Kategori | Requirement |
| :--- | :--- | :--- |
| N1 | Dependensi | Pustaka standar Python saja. Tanpa `pip install`. |
| N2 | Python | 3.11 atau lebih baru, dengan Tkinter aktif. |
| N3 | Privasi | Tidak ada data nasabah yang ditulis ke disk. |
| N4 | Portabilitas | Semua tautan dokumentasi relatif, bukan `file:`. |
| N5 | Verifikasi | `python scripts/verify_links.py` lulus sebelum commit. |
| N6 | Struktur | Entry point `test1.py`, logika `kredit.py`, evaluasi `evaluasi.py`, helper `utils.py`, UI `ui_app.py`. |

## 9. Status Implementasi

| Requirement | Status | Bukti |
| :--- | :--- | :--- |
| G1-G5 | Implemented | `kredit.py`, `evaluasi.py`, `ui_app.py`, `test1.py`. |
| N1-N4 | Implemented | Tanpa pihak ketiga, tautan relatif. |
| N5 | Implemented | `scripts/verify_links.py`. |
| N6 | Implemented | Struktur file sesuai. |
| T1 | Implemented | 44 unit test di `tests/`, dijalankan dengan `python -m unittest discover -s tests -v`. |
| T2 | Implemented | `.github/workflows/check.yml` menjalankan verifier dan unit test. |
| T3 | Implemented | Lisensi MIT di `LICENSE`. |

## 10. Asumsi

- Satu pengguna lokal, satu sesi, satu komputer.
- Bunga bulanan dipakai langsung tanpa konversi tahunan.
- Angsuran harian memakai 30 hari dan mingguan memakai 4 minggu.
- Dana talangan adalah jaminan 10%, bukan bunga tambahan.

## 11. Risiko

| Risiko | Dampak | Mitigasi |
| :--- | :--- | :--- |
| Dokumentasi tidak sinkron dengan kode | Pembaca salah paham | PRD ini jadi sumber kebenaran; jalankan `verify_links.py`. |
| Salinan folder ganda | Edit tertinggal | Tentukan clone GitHub sebagai satu source of truth. |
| Regresi logika skor | Keputusan pinjaman salah | 44 unit test di `tests/` menguji batas 70, 85, DTI 40%, bunga 0-100, dan pilihan preset/manual, dijalankan di `.github/workflows/check.yml`. |
| Hak pakai tidak jelas | Pengguna ragu memakai kode | Lisensi MIT tercantum di `LICENSE`. |

## 12. Roadmap

1. Samakan dokumentasi lama dengan PRD ini.
2. Tambah `AGENTS.md` sebagai pedoman kerja.
3. Tambah `audit.md` berisi prosedur audit.
4. Tambah `SCALABLE.md` berisi arah pengembangan.
5. Tambah pengujian unit untuk logika bisnis.
6. Tambah GitHub Actions untuk `verify_links.py` dan unit test.
7. Tambah LICENSE.
