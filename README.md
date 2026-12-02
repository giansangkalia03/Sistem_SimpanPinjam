# Sistem_SimpanPinjam

ini merupakan sistem rekomendasi pinjaman uang berdasarkan penilaian kredit internal.

Aplikasi desktop berbasis Tkinter untuk screening kredit, perhitungan Debt-to-Income Ratio (DTI), dan simulasi pinjaman modal.

Sistem ini tidak terhubung ke BI Checking. Skor dihitung dari input yang dimasukkan petugas.

## Fitur

- Skor kelayakan 0-100: riwayat pembayaran (50), rasio utang (30), stabilitas pekerjaan (15), validasi kontak (5).
- Batas cicilan aman 40% dari pendapatan bulanan.
- Simulasi bunga: pilih preset 5% / 10% / 15% (standar) / 20% per bulan, **atau** kosongkan dropdown dan isi bunga manual bilangan bulat 0-100, misal `7` (desimal dan nilai di atas 100 ditolak). Keduanya tidak dipakai bersamaan. Angsuran harian (30 kali bayar) / mingguan (4 kali bayar) / bulanan (1 kali bayar).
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

Jalankan unit test:

```powershell
python -m unittest discover -s tests -v
```

## Struktur file

| File | Fungsi |
| :--- | :--- |
| `test1.py` | Entry point, memilih GUI atau CLI. |
| `ui_app.py` | Antarmuka desktop Tkinter dan grafik. |
| `evaluasi.py` | Input data, perhitungan DTI, dan skoring. |
| `kredit.py` | Logika keputusan dan simulasi pinjaman. |
| `utils.py` | Helper validasi input. |
| `PRD.md` | Product requirements dan aturan bisnis. |
| `AGENTS.md` | Pedoman kerja agen dan developer. |
| `audit.md` | Prosedur audit repository. |
| `SCALABLE.md` | Arah dan batas skalabilitas. |
| `ARSITEKTUR_SISTEM.md` | Dokumentasi arsitektur dan alur keputusan. |
| `scripts/verify_links.py` | Pemeriksa tautan Markdown. |
| `tests/` | Unit test logika bisnis. |
| `.github/workflows/check.yml` | CI untuk verifier dan test. |
| `LICENSE` | Lisensi MIT. |
| `referensi/` | Dokumen PDF referensi bisnis. |
| `arsip/screening program.txt` | Prototipe lama, bukan kode aktif. |

## Catatan

Data nasabah tidak disimpan ke disk. Data hanya dipakai selama sesi aplikasi berjalan.

## Maintenance

Sebelum commit, periksa tautan dokumentasi:

```powershell
python scripts/verify_links.py
```

Skrip ini menolak tautan absolut `file:` dan tautan relatif yang targetnya tidak ada.
