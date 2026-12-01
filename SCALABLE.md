# Scalability Guide

Dokumen ini menjelaskan batas skala aplikasi saat ini dan arah pengembangannya.

Sumber kebenaran: `PRD.md`. Pedoman kerja: `AGENTS.md`. Prosedur audit: `audit.md`.

## 1. Kondisi Saat Ini

| Aspek | Nilai saat ini | Batas praktis |
| :--- | :--- | :--- |
| Pengguna | 1, lokal | 1 per komputer |
| Sesi | Satu sesi, satu nasabah aktif | Tidak ada antrean |
| Penyimpanan | Tidak ada | Data hilang saat aplikasi ditutup |
| Eksekusi | Satu proses Python | Satu perhitungan per klik |
| Deploy | File lokal di Windows | Tidak bisa diakses jarak jauh |
| Dependensi | Pustaka standar | Tanpa server, tanpa ORM |
| Pengujian | Manual lewat `audit.md` | Belum otomatis |

Aplikasi ini stabil untuk demo, latihan, dan screening tunggal. Belum cocok untuk operasional harian dengan banyak nasabah.

## 2. Bottleneck Utama

### 2.1 Tidak Ada Persistensi

`test1.py` memanggil `input_data_kredit()` lalu mencetak hasil. Objek `Kredit` berhenti di memori. Tidak ada riwayat, tidak ada audit trail, tidak ada laporan.

Dampak: tidak bisa menjawab "siapa yang disetujui bulan lalu?" atau "berapa NPL saat ini?".

### 2.2 Logika Terikat UI

`evaluasi.py` memanggil `input()` dan `print()` langsung. `ui_app.py` memanggil fungsi hitung dari `evaluasi` dan `kredit`. Sulit dipakai ulang untuk API atau batch tanpa refactor.

Dampak: setiap antarmuka baru harus meniru alur input.

### 2.3 Tidak Ada Unit Test

Perubahan di `kredit.py` bisa menggeser batas 70 atau 85 tanpa terdeteksi. `audit.md` bagian 4 baru berupa prosedur manual.

Dampak: regresi logika bisnis mahal dan lambat.

### 2.4 Salinan Repository Ganda

Ada clone GitHub dan folder `D:\Sistem_SimpanPinjam\program_sp01`. Edit bisa tertinggal di salah satu.

Dampak: dokumentasi dan kode bisa divergen.

### 2.5 Tanpa CI dan License

`verify_links.py` jalan manual. Repo public belum punya `LICENSE`.

Dampak: pemeriksaan bisa terlewat; hak pakai tidak jelas.

## 3. Prinsip Skalabilitas

1. **Pisahkan aturan dari antarmuka.** Logika bisnis tidak boleh memanggil `input()` atau `print()`.
2. **Satu sumber kebenaran.** Clone GitHub adalah source of truth. Folder D: bukan tempat edit.
3. **Otomatisasi apa yang bisa diotomatisasi.** Verifier, test, dan format commit lewat CI.
4. **Tambah kapasitas bertahap.** Jangan langsung database + API + web sebelum test dasar ada.
5. **Jangan tambah dependensi tanpa kebutuhan nyata.** Pustaka standar cukup untuk tahap 1-3.

## 4. Roadmap Bertahap

### Tahap 0 — Fondasi (sedang berjalan)

| Item | Status |
| :--- | :--- |
| `PRD.md` | Done, commit `2bcb5a6`. |
| `AGENTS.md` | Done, commit `e46c796`. |
| `audit.md` | Done, commit `502e5dd`. |
| `SCALABLE.md` | Done, dokumen ini. |
| Backup tag | Done, `v0.1.0-checkpoint`. |
| Link checker | Done, commit `dd223fe`. |

### Tahap 1 — Stabilitas (prioritas berikutnya)

| Item | Alasan | Estimasi |
| :--- | :--- | :--- |
| Unit test untuk `kredit.py` | Lindungi batas 70, 85, DTI 40%. | Kecil |
| Unit test untuk `evaluasi.py` | Lindungi batas DTI 30 dan 50. | Kecil |
| GitHub Actions: `verify_links.py` + `pytest` | Cegat regresi tiap push. | Kecil |
| `LICENSE` | Hak pakai jelas. | Kecil |
| Samakan bunga di `README.md` dan `ARSITEKTUR_SISTEM.md` | Tutup F1. | Kecil |
| Pindahkan `screening program.txt` ke `arsip/` | Tutup F2. | Kecil |

Output tahap 1: perubahan logika terdeteksi otomatis. Masih tanpa database.

### Tahap 2 — Pemisahan Lapisan

| Item | Perubahan |
| :--- | :--- |
| Modul `domain.py` | Pindahkan `Kredit` murni tanpa format string UI. |
| Modul `use_case.py` | Fungsi `.evaluate(data) -> Keputusan` tanpa I/O. |
| Modul `formatter.py` | Pindahkan string hasil dari `kredit.py`. |
| Adapter CLI/GUI | Panggil `use_case`, lalu format. |

`hitung_skor`, `batas_cicilan_maksimal`, dan `pinjaman_maksimal_kemampuan` tetap jadi fungsi murni. Ini prasyarat untuk API dan batch.

Output tahap 2: logika bisa dipanggil dari mana saja.

### Tahap 3 — Persistensi Ringan

| Item | Pilihan |
| :--- | :--- |
| Database | SQLite, file `data/simpan_pinjam.db`. |
| Tabel | `nasabah`, `penilaian`, `keputusan`. |
| Akses | `sqlite3` dari pustaka standar. |
| Migrasi | File SQL versi di `migrations/`. |

`data/` dan `*.db` sudah masuk `.gitignore`. Jangan commit database berisi data nasabah.

Output tahap 3: riwayat tersimpan, bisa dibuat laporan.

### Tahap 4 — Multi-User dan Akses Jarak Jauh

| Item | Pilihan |
| :--- | :--- |
| API | FastAPI atau standard library `http.server` untuk versi minimal. |
| Autentikasi | Login + role: petugas, pengelola, admin. |
| Server | Jalankan di LAN, bukan internet publik. |
| Audit log | Catat siapa mengubah apa dan kapan. |

Ini titik di mana dependensi pihak ketiga mulai masuk. Tambahkan `requirements.txt` di tahap ini.

### Tahap 5 — Operasional Skala Penuh

| Item | Catatan |
| :--- | :--- |
| PostgreSQL | Ganti SQLite saat concurrency naik. |
| Background job | Hitung ulang skor dan reminder jatuh tempo. |
| Monitoring | Log error dan metrik latensi. |
| Backup otomatis | Jadwal dump database. |
| Deployment | Docker atau service Windows. |

Jangan mulai dari tahap 5. Tahap 1-3 harus lulus audit dulu.

## 5. Aturan Pertimbangan Dependensi

| Kebutuhan | Dependensi |
| :--- | :--- |
| Test | `pytest` (tahap 1) |
| Database | `sqlite3` bawaan (tahap 3) |
| API | FastAPI + uvicorn (tahap 4) |
| ORM | Tidak wajib. `sqlite3` langsung cukup sampai tahap 4. |

Sebelum menambah paket, jawab tiga pertanyaan:

1. Apakah pustaka standar bisa?
2. Apakah masalahnya nyata atau dugaan?
3. Apakah bisa dikembalikan tanpa migrasi data?

## 6. Indikator Siap Naik Tahap

| Dari | Ke | Syarat |
| :--- | :--- | :--- |
| 0 | 1 | `audit.md` A1-A10 lulus. |
| 1 | 2 | CI hijau, test batas lulus, F1-F6 tertutup. |
| 2 | 3 | Semua UI/CLI memakai `use_case`, tidak ada duplikat rumus. |
| 3 | 4 | Database punya migrasi dan backup teruji. |
| 4 | 5 | Beban nyata >1 pengguna bersamaan. |

## 7. Risiko Skalabilitas

| Risiko | Dampak | Mitigasi |
| :--- | :--- | :--- |
| Refactor besar tanpa test | Logika berubah diam-diam | Tahap 1 sebelum tahap 2. |
| Database dipush ke GitHub | Data nasabah bocor | `.gitignore` + audit A8. |
| Bunga tidak sinkron | Keputusan salah | `PRD.md` jadi acuan, test batas. |
| Dua folder aktif | Edit tertinggal | Clone GitHub satu-satunya source of truth. |
| CI tidak dijalankan | Regresi lolos | Wajib status check di branch protection. |

## 8. Checklist Sebelum Naik Tahap

- [ ] `python scripts/verify_links.py` lulus.
- [ ] `git diff --check` bersih.
- [ ] Unit test batas 70, 85, DTI 30, DTI 40 lulus.
- [ ] CI hijau.
- [ ] Temuan terbuka di `audit.md` ditinjau.
- [ ] Commit dan tag di-push.
- [ ] Remote diverifikasi.
