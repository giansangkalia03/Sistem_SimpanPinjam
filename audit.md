# Audit Prosedur

Dokumen ini berisi prosedur audit repository. Jalankan sebelum commit besar, sebelum rilis, dan saat menerima perubahan dari orang lain.

Prinsip: rational, computational thinking, double checking, well structured. Lihat `AGENTS.md`.

## 1. Tujuan Audit

- Memastikan dokumentasi sesuai dengan kode.
- Memastikan tidak ada data sensitif atau path lokal yang terekspos.
- Memastikan working tree bersih dan remote sinkron.
- Memastikan perubahan bisa dikembalikan jika diperlukan.

## 2. Daftar Pemeriksaan

| ID | Pemeriksaan | Perintah | Lulus jika |
| :--- | :--- | :--- | :--- |
| A1 | Status working tree | `git status --short --branch` | Tidak ada `M`, `??`, atau `ahead/behind`. |
| A2 | Format diff | `git diff --check` | Tidak ada output. |
| A3 | Tautan Markdown | `python scripts/verify_links.py` | `OK: ... semua tautan valid.` |
| A4 | Path absolut | `grep` untuk `file:///` dan `d:\` | Hasil hanya berupa contoh di dokumentasi. Tidak ada tautan aktif. |
| A5 | Kompilasi Python | `python -m py_compile *.py` | Exit code 0. |
| A6 | Logika batas skor | Lihat bagian 4 | Semua kasus sesuai tabel. |
| A7 | Dependensi | `grep` untuk `^import\|^from` | Hanya pustaka standar dan modul lokal. |
| A8 | Data sensitif | Lihat bagian 5 | Tidak ada password, token, atau data nasabah nyata. |
| A9 | Remote sinkron | `git ls-remote origin refs/heads/main` | Sama dengan `git rev-parse HEAD`. |
| A10 | Tag backup | `git ls-remote --tags origin` | Tag checkpoint terdaftar. |

## 3. Cara Menjalankan di Windows

Buka PowerShell di folder repository:

```powershell
cd "C:\Users\HP\Documents\GitHub\Sistem_SimpanPinjam"
```

Jalankan berurutan:

```powershell
git status --short --branch
git diff --check
python scripts/verify_links.py
python -m py_compile evaluasi.py kredit.py utils.py ui_app.py test1.py scripts/verify_links.py
```

Untuk A4, pakai:

```powershell
Select-String -Path *.md,*.py -Pattern 'file:///', '[cd]:\\'
```

Untuk A7, pakai:

```powershell
Select-String -Path *.py -Pattern '^import ','^from '
```

## 4. Uji Logika Bisnis

Gunakan nilai batas. Ini menangkap bug off-by-one.

| Kasus | Skor / Input | Hasil expected |
| :--- | :--- | :--- |
| B1 | Riwayat 50, DTI 30, kerja 15, kontak 5 | Skor 100, kategori Sangat Layak. |
| B2 | Skor tepat 85 | 100% permintaan. |
| B3 | Skor tepat 70 | Persentase 50%. |
| B4 | Skor 69 | Ditolak, pinjaman Rp0. |
| B5 | DTI tepat 30% | Skor rasio 20. |
| B6 | DTI 29.9% | Skor rasio 30. |
| B7 | DTI 50% | Skor rasio 20. |
| B8 | DTI 50.1% | Skor rasio 10. |
| B9 | Cicilan eksisting = batas 40% | Kapasitas 0, pinjaman Rp0. |
| B10 | Bunga 20%, pendapatan 10 juta, cicilan 0 | Maksimal = `4.000.000 / 1.2 = 3.333.333`. |

Rumus ada di `PRD.md` bagian 7. Implementasi ada di `kredit.py` dan `evaluasi.py`.

## 5. Pemeriksaan Data Sensitif

Cari pola berikut sebelum push ke public repo:

```powershell
Select-String -Path * -Pattern 'password','passwd','secret','token','api[_-]?key','BEGIN .*PRIVATE KEY'
```

Yang boleh ada:

- Nama contoh seperti `Tanpa Nama` atau `Peminjam`.
- Angka contoh di `PRD.md` dan `ARSITEKTUR_SISTEM.md`.

Yang tidak boleh ada:

- Nama nasabah nyata.
- Nomor KTP, NIK, rekening, atau telepon.
- Token GitHub, password, atau kunci privat.
- File `.env`, `.db`, `.sqlite3`, `.pem`, `.key`.

`.gitignore` sudah menolak sebagian file di atas. Tetap lakukan pemeriksaan manual.

## 6. Uji Negatif Verifier

Verifier harus gagal saat ada tautan rusak. Uji ini dibuat saat `dd223fe`.

```powershell
$bad = '_selftest_bad_links.md'
Set-Content -Path $bad -Value '[abs](file:///d:/x.md)`n[missing](tidak_ada.md)'
python scripts/verify_links.py
Remove-Item $bad
```

Expected: exit code `1`, dua baris error. Hapus file uji setelahnya.

## 7. Audit Sebelum Rilis

1. Jalankan A1 sampai A10.
2. Pastikan `PRD.md` bagian 9 sesuai dengan kondisi terbaru.
3. Perbarui `ARSITEKTUR_SISTEM.md` jika alur berubah.
4. Buat tag baru, misal `v0.2.0`.
5. Push commit dan tag.
6. Cek raw file di GitHub untuk memastikan isi sesuai lokal.

## 8. Audit Setelah Clone di Mesin Baru

1. `git clone <url>`.
2. `python scripts/verify_links.py`.
3. `python test1.py --cli` lalu masukkan data uji.
4. Tutup dengan `n`.
5. `python test1.py` untuk cek GUI.
6. Jika semua lulus, mesin baru siap.

## 9. Catatan Temuan Terbuka

| ID | Temuan | Status |
| :--- | :--- | :--- |
| F1 | `ARSITEKTUR_SISTEM.md` dan `README.md` menyebut bunga 15%/20%, padahal kode punya 5%/10%/15%/20%. | Closed di `67abf57` lanjutan docs. |
| F2 | `screening program.txt` berisi kode prototipe lama. | Closed: dipindah ke `arsip/`. |
| F3 | Folder `D:\Sistem_SimpanPinjam\program_sp01` adalah salinan ganda. | Closed: ditandai `README-ARSIP.md`, kode disinkronkan. |
| F4 | Belum ada unit test otomatis untuk logika bisnis. | Closed: 40 test di `tests/` (24 di `test_evaluasi.py`, 16 di `test_kredit.py`). |
| F5 | Belum ada GitHub Actions. | Closed: `.github/workflows/check.yml`. |
| F6 | Belum ada LICENSE. | Closed: MIT, `LICENSE`. |
| F7 | Logika keputusan diduplikasi di GUI dan CLI. | Closed di `c4df2b5`. |
| F8 | Parser rupiah diduplikasi di GUI dan CLI. | Closed di `67abf57`. |
| F9 | README mengklaim terhubung ke BI Checking. | Closed: diklarifikasi. |
| F10 | `hitung_skor_rasio_utang` bisa dibagi 0 jika dipanggil langsung. | Closed: guard ditambah. |

Tutup temuan dengan mengubah status menjadi `Closed` dan sebut commit yang menyelesaikannya.

## 10. Checklist Audit

- [ ] A1 sampai A10 lulus.
- [ ] Kasus B1 sampai B10 sesuai.
- [ ] Pemeriksaan data sensitif bersih.
- [ ] Uji negatif verifier dilakukan saat verifier berubah.
- [ ] Temuan terbuka ditinjau.
- [ ] Commit dan tag di-push.
- [ ] Remote diverifikasi.
