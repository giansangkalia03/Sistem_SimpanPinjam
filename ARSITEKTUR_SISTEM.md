# Arsitektur Sistem Penilaian Kredit & Simulasi Pinjaman Modal

Dokumen ini menjelaskan arsitektur sistem modular aplikasi desktop yang terdiri dari [test1.py](file:///d:/Sistem_SimpanPinjam/program_sp01/test1.py), [ui_app.py](file:///d:/Sistem_SimpanPinjam/program_sp01/ui_app.py), [evaluasi.py](file:///d:/Sistem_SimpanPinjam/program_sp01/evaluasi.py), [kredit.py](file:///d:/Sistem_SimpanPinjam/program_sp01/kredit.py), dan [utils.py](file:///d:/Sistem_SimpanPinjam/program_sp01/utils.py), yang diselaraskan dengan referensi bisnis pada [Rangkuman Sistem Pinjaman Modal.pdf](file:///d:/Sistem_SimpanPinjam/program_sp01/referensi/Rangkuman%20Sistem%20Pinjaman%20Modal.pdf) dan [SISTEM BISNIS PIJAMAN MODAL LENGKAP.pdf](file:///d:/Sistem_SimpanPinjam/program_sp01/referensi/SISTEM%20BISNIS%20PIJAMAN%20MODAL%20LENGKAP.pdf).

---

## 1. Tujuan & Ruang Lingkup Sistem

Sistem ini berfungsi sebagai **alat screening dan scoring kredit cepat** (*Automated Credit Scoring & Loan Sizing*) untuk membantu pengelola pinjaman modal dalam:
1. Mengevaluasi kelayakan calon nasabah secara objektif menggunakan 4 faktor berbobot (total 100 poin).
2. Menghitung **Debt-to-Income Ratio (DTI)** otomatis dari pendapatan dan cicilan eksisting.
3. Menentukan plafon pinjaman yang disetujui berdasarkan skor kelayakan sekaligus membatasinya agar total cicilan tidak melebihi **40% pendapatan bulanan**.
4. Menyediakan simulasi **bunga bulanan (15% / 20%)**, **angsuran (harian / mingguan / bulanan)**, dan **dana talangan/jaminan (10%)**.

---

## 2. Arsitektur Komponen & Alur Data

Sistem dibangun dengan pendekatan berorientasi objek (*Object-Oriented*) sederhana yang terbagi ke dalam 3 lapisan:

```mermaid
flowchart LR
    T["test1.py\n(Entry Point: GUI / --cli)"] --> UI["ui_app.py\n(Desktop UI Tkinter)"]
    UI --> E["evaluasi.py\n(Perhitungan DTI & Scoring)"]
    UI --> K["kredit.py\n(Class Kredit: Keputusan & Simulasi)"]
    E --> K
    U["utils.py\n(Helper CLI)"] --> E
```

### A. Lapisan Input & Utilitas ([utils.py](file:///d:/Sistem_SimpanPinjam/program_sp01/utils.py) & [evaluasi.py](file:///d:/Sistem_SimpanPinjam/program_sp01/evaluasi.py))
- `input_angka_valid()` & `pilih_opsi()` di [utils.py](file:///d:/Sistem_SimpanPinjam/program_sp01/utils.py): validasi input numerik serta helper menu kategori berbobot.
- `input_data_kredit()` & `pilih_skema_bunga_dan_angsuran()` di [evaluasi.py](file:///d:/Sistem_SimpanPinjam/program_sp01/evaluasi.py): mengumpulkan data finansial, pilihan bunga (`15%`/`20%`), dan frekuensi angsuran (`harian`/`mingguan`/`bulanan`).
- Evaluator faktor risiko di [evaluasi.py](file:///d:/Sistem_SimpanPinjam/program_sp01/evaluasi.py):
  - `evaluasi_riwayat_pembayaran()` (bobot **50%**)
  - `hitung_skor_rasio_utang()` (bobot **30%**)
  - `evaluasi_stabilitas_pekerjaan()` (bobot **15%**)
  - `evaluasi_validasi_kontak()` (bobot **5%**)

### B. Lapisan Logika Bisnis ([kredit.py](file:///d:/Sistem_SimpanPinjam/program_sp01/kredit.py) — `class Kredit`)
- `hitung_skor()`: Menjumlahkan keempat skor faktor menjadi total skor `0–100`.
- `batas_cicilan_maksimal()`: Menghitung batas cicilan aman sebesar `40% × Pendapatan Bulanan`.
- `pinjaman_maksimal_kemampuan()`: Menghitung batas modal pinjaman aman menggunakan rumus referensi:
  $$\text{Pinjaman Maksimal} = \frac{\max(0,\; \text{Batas Cicilan 40\%} - \text{Cicilan Eksisting})}{1 + \text{Bunga Bulanan}}$$
- `keputusan_pinjaman()`: Menggabungkan hasil skor kelayakan dengan batas kemampuan bayar (DTI), lalu menghitung bunga, total pengembalian, estimasi angsuran, dan dana talangan 10%.

### C. Lapisan Antarmuka Desktop & Visualisasi ([ui_app.py](file:///d:/Sistem_SimpanPinjam/program_sp01/ui_app.py) & [test1.py](file:///d:/Sistem_SimpanPinjam/program_sp01/test1.py))
- [ui_app.py](file:///d:/Sistem_SimpanPinjam/program_sp01/ui_app.py) (`AplikasiKredit`): menyediakan antarmuka desktop berbasis **Tkinter/ttk** yang dirancang ramah untuk pengguna awam:
  - Menggunakan istilah sehari-hari (tanpa jargon teknis seperti *DTI* atau *bobot skoring*).
  - Kartu metrik ringkas (Pinjaman Disetujui, Cicilan per Periode, Total Pengembalian, Jaminan/Talangan 10%) dan penjelasan alasan keputusan dalam bahasa sederhana.
  - **Grafik Pembagian Gaji & Batas Aman 40%** (`tk.Canvas`): memvisualisasikan porsi Cicilan Lama, Cicilan Baru, dan Sisa Gaji terhadap garis batas aman 40%.
  - **Grafik Penilaian 4 Aspek Peminjam** (`tk.Canvas`): diagram batang berwarna (hijau/kuning/merah) untuk Kebiasaan Bayar, Beban Utang, Pekerjaan, dan Kejelasan Kontak.
- [test1.py](file:///d:/Sistem_SimpanPinjam/program_sp01/test1.py): menjalankan GUI desktop secara default (`python test1.py`) atau mode terminal jika dijalankan dengan `python test1.py --cli`.

---

## 3. Alur Keputusan & Penilaian Kredit

```mermaid
flowchart TD
    Start(["Mulai: Input Data Nasabah"]) --> Input["Input Pendapatan, Cicilan,\nPermintaan Pinjaman, Bunga & Opsi Angsuran"]
    Input --> CalcDTI["Hitung Rasio Utang =\n(Cicilan / Pendapatan) x 100%"]
    CalcDTI --> Score["Hitung Total Skor\n(Riwayat 50 + DTI 30 + Pekerjaan 15 + Kontak 5)"]
    Score --> Check{"Total Skor?"}

    Check -->|"< 70"| Reject["Tidak Layak\nPinjaman Ditolak (Rp0)"]
    Check -->|"70 - 84"| Mid["Cukup Layak\nPlafon Skor = 50% - 70% Permintaan"]
    Check -->|">= 85"| High["Sangat Layak\nPlafon Skor = 100% Permintaan"]

    Mid --> CapCheck["Bandingkan dengan\nPinjaman Maksimal Kemampuan (DTI 40%)"]
    High --> CapCheck
    CapCheck --> Final["Pinjaman Final =\nmin(Plafon Skor, Maks Kemampuan)"]
    Final --> Sim["Hitung Bunga, Total Bayar,\nAngsuran & Dana Talangan 10%"]
    Sim --> End(["Tampilkan Ringkasan & Keputusan"])
    Reject --> End
```

---

## 4. Matriks Kesesuaian dengan Dokumen Referensi

| Aspek Bisnis | Ketentuan pada Referensi | Implementasi di `test1.py` |
| :--- | :--- | :--- |
| **Faktor Riwayat Pembayaran** | Bobot 50% (50 / 30 / 10 poin) | `evaluasi_riwayat_pembayaran()` |
| **Faktor Rasio Utang (DTI)** | Bobot 30% (`Cicilan / Pendapatan × 100%`; `<30%`: 30, `30–50%`: 20, `>50%`: 10) | `hitung_skor_rasio_utang()` |
| **Faktor Stabilitas Pekerjaan** | Bobot 15% (15 / 10 / 5 poin) | `evaluasi_stabilitas_pekerjaan()` |
| **Faktor Validasi Kontak** | Bobot 5% (5 / 3 / 0 poin) | `evaluasi_validasi_kontak()` |
| **Ambang Keputusan Skor** | `85–100`: 100% permintaan; `70–84`: 50–70% permintaan; `<70`: ditolak | `Kredit.keputusan_pinjaman()` |
| **Batas Cicilan Aman** | Maksimal 30–40% dari pendapatan bulanan | `Kredit.batas_cicilan_maksimal()` (40%) |
| **Formula Modal Pinjaman Maks.** | `Cicilan Maksimal / (1 + Bunga)` | `Kredit.pinjaman_maksimal_kemampuan()` |
| **Skema Bunga & Angsuran** | Referensi: 15–20%/bulan; Aplikasi: 5%, 10%, 15%, 20%/bulan; angsuran harian / mingguan / bulanan | `pilih_skema_bunga_dan_angsuran()` & `BUNGA_OPTIONS` |
| **Mitigasi Dana Talangan** | Setoran jaminan dana talangan 10% dari pinjaman | Dihitung di `Kredit.keputusan_pinjaman()` |

---

## 5. Rencana Pengembangan Lanjutan (Roadmap)

Fitur operasional dari referensi yang dapat ditambahkan pada iterasi berikutnya:
1. **Penyimpanan Data & Tracking NPL:** Menyimpan data nasabah dan riwayat pembayaran ke database (SQLite/CSV/Excel) untuk memantau rasio NPL (target `< 2–5%`).
2. **Manajemen Portofolio & Alokasi Modal:** Pemisahan alokasi modal aktif (`75%`) dan dana cadangan (`25%`), serta diversifikasi sektor usaha nasabah.
3. **Sistem Peringatan Dini & Denda:** Reminder jatuh tempo (`H-2` / rutin) dan perhitungan denda keterlambatan (`5%` per minggu).
