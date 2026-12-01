# AGENTS.md

Pedoman untuk agen AI dan developer yang bekerja di repository ini.

Terapkan empat prinsip pada setiap pekerjaan: rational, computational thinking, double checking, well structured.

## 1. Prinsip Kerja

### Rational

- Gunakan fakta dari kode dan dokumen, bukan asumsi.
- Sebut bukti saat menyatakan suatu perilaku. Contoh: `kredit.py:39` untuk batas 40%.
- Jika dua sumber bertentangan, prioritize kode aktual, lalu perbarui dokumentasi.
- Jika informasi kurang, tanya. Jangan mengarang.

### Computational Thinking

- Pecah tugas menjadi langkah kecil yang bisa diverifikasi.
- Definisikan input, aturan, dan output sebelum menulis.
- Cari kasus tepi: `skor = 70`, `skor = 85`, `cicilan = 0`, `pendapatan = 0`, `pinjaman final = 0`.
- Uji satu perubahan sebelum menambah perubahan lain.

### Double Checking

- Cek ulang setelah edit: baca file, jalankan verifier, bandingkan dengan sumber.
- Uji positif dan negatif. Contoh: `verify_links.py` harus lulus pada file bersih dan gagal pada tautan rusak.
- Sebelum commit: `git status`, `git diff --check`, dan verifier relevan.
- Setelah push: cek `git ls-remote` atau raw file di GitHub.

### Well Structured

- Satu file, satu tanggung jawab.
- Nama file dan fungsi deskriptif, konsisten dengan yang ada.
- Dokumentasi memakai heading, tabel, dan daftar. Hindari paragraf panjang.
- Jalur file di dokumentasi selalu relatif. Dilarang `file:///` atau jalur absolut.
- Perubahan kecil lebih baik dari perubahan besar yang sulit di-audit.

## 2. Sumber Kebenaran

| Pertanyaan | Sumber |
| :--- | :--- |
| Apa produk dan aturannya? | `PRD.md` |
| Apa arsitektur dan alur keputusan? | `ARSITEKTUR_SISTEM.md` |
| Bagaimana menjalankan aplikasi? | `README.md` |
| Apa kontrak logika bisnis? | `kredit.py`, `evaluasi.py` |
| Apa batas input dan validasi? | `utils.py` |
| Bagaimana UI bekerja? | `ui_app.py` |

Jika `PRD.md` bertentangan dengan kode, perbarui `PRD.md` setelah dikonfirmasi.

## 3. Peta Repository

| File | Tanggung jawab |
| :--- | :--- |
| `test1.py` | Entry point CLI/GUI. |
| `ui_app.py` | Antarmuka Tkinter dan grafik. |
| `evaluasi.py` | Input, DTI, skoring. |
| `kredit.py` | Keputusan dan simulasi pinjaman. |
| `utils.py` | Validasi input dan menu. |
| `PRD.md` | Product requirements. |
| `AGENTS.md` | Pedoman kerja ini. |
| `ARSITEKTUR_SISTEM.md` | Arsitektur dan alur. |
| `README.md` | Instruksi penggunaan. |
| `audit.md` | Prosedur audit. |
| `SCALABLE.md` | Arah pengembangan. |
| `scripts/verify_links.py` | Pemeriksa tautan Markdown. |
| `referensi/` | Dokumen PDF bisnis. |

## 4. Alur Kerja Standar

1. Baca `PRD.md` dan file terkait sebelum mengubah apa pun.
2. Pastikan working tree bersih: `git status --short --branch`.
3. Untuk perubahan dokumentasi, buat backup atau tag jika perubahan besar.
   Contoh: `git tag -a v0.1.0-checkpoint -m "Checkpoint"`.
4. Edit satu file atau satu topik.
5. Jalankan verifikasi:
   - Dokumentasi: `python scripts/verify_links.py`
   - Python: `python -m py_compile <file>.py`
   - Logika bisnis: uji batas 70, 85, dan DTI 40%.
6. Cek `git diff --check`.
7. Commit dengan format pesan: `docs: ...`, `feat: ...`, `fix: ...`, `chore: ...`, `refactor: ...`.
8. Push, lalu verifikasi remote.

## 5. Aturan Perubahan Kode

- Jangan ubah rumus di `kredit.py` tanpa update `PRD.md` dan test.
- Jangan tambah dependensi pihak ketiga. Proyek sengaja memakai pustaka standar.
- Jangan simpan data nasabah ke disk.
- Jangan pakai path absolut di kode maupun dokumentasi.
- Jangan hapus komentar existing kecuali diminta.
- Pertahankan gaya penamaan snake_case untuk fungsi dan variabel.

## 6. Aturan Dokumentasi

- Semua tautan relatif terhadap file yang memuatnya.
- Contoh benar: `(kredit.py)`, `(referensi/Rangkuman%20Sistem%20Pinjaman%20Modal.pdf)` di dalam tanda kurung tautan.
- Contoh salah: `(file:///d:/...)` di dalam tanda kurung tautan.
- Gunakan bahasa Indonesia konsisten dengan file existing.
- Angka, path, perintah, dan error ditulis persis.

## 7. Format Commit

```
<tipe>: <ringkasan pendek>

- <perubahan 1>
- <perubahan 2>
```

Tipe: `docs`, `feat`, `fix`, `chore`, `refactor`, `test`, `ci`.

## 8. Checklist Sebelum Selesai

- [ ] Fakta diverifikasi dari kode atau dokumen.
- [ ] Satu perubahan per langkah.
- [ ] Verifier relevan lulus.
- [ ] Uji negatif dilakukan untuk checker atau fitur baru.
- [ ] `git diff --check` bersih.
- [ ] Commit dan push berhasil.
- [ ] Remote diverifikasi.
