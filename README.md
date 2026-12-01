# Sistem_SimpanPinjam

ini merupakan sistem rekomendasi pinjaman uang berdasarkan score kredit BI CHECK

Aplikasi desktop berbasis Tkinter untuk screening kredit, perhitungan Debt-to-Income Ratio (DTI), dan simulasi pinjaman modal.

## Fitur

- Skor kelayakan 0-100: riwayat pembayaran (50), rasio utang (30), stabilitas pekerjaan (15), validasi kontak (5).
- Batas cicilan aman 40% dari pendapatan bulanan.
- Simulasi bunga 15% / 20% per bulan dan angsuran harian / mingguan / bulanan.
- Dana talangan / jaminan 10% dari pinjaman.
- Grafik pembagian gaji dan grafik penilaian 4 aspek.

## Persyaratan

- Windows 10 / 11.
- Python 3.11 dari python.org. Saat install, centang **tcl/tk and IDLE** agar Tkinter tersedia.
- Tidak ada paket pihak ketiga. Semua modul menggunakan pustaka standar Python.

## Cara menjalankan

Buka PowerShell di folder proyek, lalu jalankan salah satu:

```powershell
python test1.py
python test1.py --cli
python ui_app.py
```

`python test1.py` membuka antarmuka grafis. `python test1.py --cli` menjalankan mode terminal.

## Struktur file

| File | Fungsi |
| :--- | :--- |
| `test1.py` | Entry point, memilih GUI atau CLI. |
| `ui_app.py` | Antarmuka desktop Tkinter dan grafik. |
| `evaluasi.py` | Input data, perhitungan DTI, dan skoring. |
| `kredit.py` | Logika keputusan dan simulasi pinjaman. |
| `utils.py` | Helper validasi input. |
| `ARSITEKTUR_SISTEM.md` | Dokumentasi arsitektur dan alur keputusan. |
| `referensi/` | Dokumen PDF referensi bisnis. |
| `screening program.txt` | Catatan program. |

## Catatan

Data nasabah tidak disimpan ke disk. Data hanya dipakai selama sesi aplikasi berjalan.

## Maintenance

Sebelum commit, periksa tautan dokumentasi:

```powershell
python scripts/verify_links.py
```

Skrip ini menolak tautan absolut `file:` dan tautan relatif yang targetnya tidak ada.
