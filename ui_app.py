import tkinter as tk
from tkinter import messagebox, ttk

from evaluasi import hitung_skor_rasio_utang
from kredit import Kredit


RIWAYAT_OPTIONS = {
    "Selalu bayar tepat waktu": 50,
    "Pernah telat 1-2 kali": 30,
    "Sering menunggak / telat": 10,
}

STABILITAS_OPTIONS = {
    "Kerja tetap / usaha lancar > 2 tahun": 15,
    "Kerja kontrak / usaha baru": 10,
    "Penghasilan tidak tetap": 5,
}

KONTAK_OPTIONS = {
    "Semua kontak jelas & bisa dihubungi": 5,
    "Kontak ada tapi kurang mendukung": 3,
    "Kontak sulit dihubungi / tidak jelas": 0,
}

BUNGA_OPTIONS = {
    "5% per bulan": 0.05,
    "10% per bulan": 0.10,
    "15% per bulan (Standar)": 0.15,
    "20% per bulan": 0.20,
}

ANGSURAN_OPTIONS = {
    "Setiap Hari (30 hari)": "harian",
    "Setiap Minggu (4 minggu)": "mingguan",
    "Sekali Sebulan (1 bulan)": "bulanan",
}


class PlaceholderEntry(ttk.Entry):
    """Entry ttk dengan dukungan teks placeholder yang otomatis hilang saat fokus."""

    def __init__(self, master=None, placeholder="", **kwargs):
        self.placeholder = placeholder
        self._has_placeholder = False
        super().__init__(master, **kwargs)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        self.show_placeholder()

    def _on_focus_in(self, _event=None):
        if self._has_placeholder:
            self.delete(0, tk.END)
            self.configure(style="TEntry")
            self._has_placeholder = False

    def _on_focus_out(self, _event=None):
        if not super().get().strip():
            self.show_placeholder()

    def show_placeholder(self):
        self.delete(0, tk.END)
        if self.placeholder:
            self.insert(0, self.placeholder)
            self.configure(style="Placeholder.TEntry")
            self._has_placeholder = True
        else:
            self.configure(style="TEntry")
            self._has_placeholder = False

    def get_value(self):
        if self._has_placeholder:
            return ""
        return super().get()

    def reset(self):
        self.show_placeholder()


class AplikasiKredit(tk.Tk):
    """Aplikasi desktop ramah pengguna awam dengan visualisasi grafik penilaian kredit."""

    def __init__(self):
        super().__init__()
        self.title("Kalkulator Kelayakan & Simulasi Pinjaman")
        self.geometry("1120x740")
        self.minsize(980, 660)
        self.configure(bg="#F1F5F9")

        self._last_result = None
        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#F1F5F9")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("Header.TLabel", background="#1E3A8A", foreground="#FFFFFF", font=("Segoe UI", 15, "bold"))
        style.configure("SubHeader.TLabel", background="#1E3A8A", foreground="#DBEAFE", font=("Segoe UI", 9))
        style.configure("CardTitle.TLabel", background="#FFFFFF", foreground="#0F172A", font=("Segoe UI", 11, "bold"))
        style.configure("Field.TLabel", background="#FFFFFF", foreground="#334155", font=("Segoe UI", 9))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 9))
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(10, 9))
        style.configure("TEntry", foreground="#0F172A")
        style.configure("Placeholder.TEntry", foreground="#94A3B8")

    def _build_ui(self):
        header = tk.Frame(self, bg="#1E3A8A", padx=22, pady=14)
        header.pack(fill="x")
        ttk.Label(header, text="Kalkulator Kelayakan & Simulasi Pinjaman", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Isi data peminjam di sebelah kiri untuk melihat hasil keputusan, cicilan, dan grafik analisis secara langsung.",
            style="SubHeader.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True)
        main_container.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)

        self.scroll_canvas = tk.Canvas(main_container, bg="#F1F5F9", highlightthickness=0)
        self.scroll_canvas.grid(row=0, column=0, sticky="nsew")

        v_scroll = ttk.Scrollbar(main_container, orient="vertical", command=self.scroll_canvas.yview)
        v_scroll.grid(row=0, column=1, sticky="ns")
        self.scroll_canvas.configure(yscrollcommand=v_scroll.set)

        main_frame = ttk.Frame(self.scroll_canvas, padding=16)
        self._scroll_win_id = self.scroll_canvas.create_window((0, 0), window=main_frame, anchor="nw")

        main_frame.columnconfigure(0, weight=4, minsize=360)
        main_frame.columnconfigure(1, weight=6, minsize=460)
        main_frame.rowconfigure(0, weight=1)

        def _sync_scroll_layout(event=None):
            cw = self.scroll_canvas.winfo_width()
            ch = self.scroll_canvas.winfo_height()
            req_h = main_frame.winfo_reqheight()
            target_w = max(cw, 1)
            target_h = max(ch, req_h)
            self.scroll_canvas.itemconfigure(self._scroll_win_id, width=target_w, height=target_h)
            self.scroll_canvas.configure(scrollregion=(0, 0, target_w, target_h))

        def _on_mousewheel(event):
            if main_frame.winfo_reqheight() > self.scroll_canvas.winfo_height():
                self.scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        main_frame.bind("<Configure>", _sync_scroll_layout)
        self.scroll_canvas.bind("<Configure>", _sync_scroll_layout)
        self.bind_all("<MouseWheel>", _on_mousewheel)

        self._build_form_panel(main_frame)
        self._build_result_panel(main_frame)

    def _build_form_panel(self, parent):
        outer = tk.Frame(parent, bg="#E2E8F0", padx=1, pady=1)
        outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        card = ttk.Frame(outer, style="Card.TFrame", padding=16)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="1. Data Peminjam", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))

        # Tombol aksi diletakkan tetap di bawah agar tidak pernah terpotong
        btn_frame = ttk.Frame(card, style="Card.TFrame")
        btn_frame.pack(side="bottom", fill="x", pady=(10, 0))
        btn_frame.columnconfigure(0, weight=2)
        btn_frame.columnconfigure(1, weight=1)

        ttk.Button(btn_frame, text="Cek Kelayakan & Hitung", style="Primary.TButton", command=self._proses_evaluasi).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        ttk.Button(btn_frame, text="Ulangi", style="Secondary.TButton", command=self._reset_form).grid(
            row=0, column=1, sticky="ew"
        )

        tips = tk.Label(
            card,
            text="Catatan: Cicilan ideal maksimal 40% dari gaji agar keuangan tetap aman.",
            bg="#EFF6FF",
            fg="#1E40AF",
            font=("Segoe UI", 8),
            padx=8,
            pady=6,
            anchor="w",
        )
        tips.pack(side="bottom", fill="x", pady=(6, 0))

        form_grid = ttk.Frame(card, style="Card.TFrame")
        form_grid.pack(fill="both", expand=True)
        form_grid.columnconfigure(1, weight=1)

        self.var_bunga = tk.StringVar(value="15% per bulan (Standar)")
        self.var_angsuran = tk.StringVar(value="Setiap Minggu (4 minggu)")
        self.var_riwayat = tk.StringVar(value=list(RIWAYAT_OPTIONS.keys())[0])
        self.var_stabilitas = tk.StringVar(value=list(STABILITAS_OPTIONS.keys())[0])
        self.var_kontak = tk.StringVar(value=list(KONTAK_OPTIONS.keys())[0])

        self.entry_nama = PlaceholderEntry(
            form_grid, placeholder="Contoh: Budi Santoso", font=("Segoe UI", 9)
        )
        self.entry_pendapatan = PlaceholderEntry(
            form_grid, placeholder="Contoh: 5.000.000", font=("Segoe UI", 9)
        )
        self.entry_cicilan = PlaceholderEntry(
            form_grid, placeholder="Contoh: 500.000 (0 jika tidak ada)", font=("Segoe UI", 9)
        )
        self.entry_permintaan = PlaceholderEntry(
            form_grid, placeholder="Contoh: 2.000.000", font=("Segoe UI", 9)
        )

        fields = [
            ("Nama Peminjam", self.entry_nama),
            ("Gaji / Penghasilan (Rp)", self.entry_pendapatan),
            ("Cicilan Utang Lain (Rp)", self.entry_cicilan),
            ("Jumlah Pinjaman (Rp)", self.entry_permintaan),
            (
                "Bunga Pinjaman",
                ttk.Combobox(form_grid, textvariable=self.var_bunga, values=list(BUNGA_OPTIONS.keys()), state="readonly"),
            ),
            (
                "Cara Bayar Cicilan",
                ttk.Combobox(
                    form_grid, textvariable=self.var_angsuran, values=list(ANGSURAN_OPTIONS.keys()), state="readonly"
                ),
            ),
            (
                "Kebiasaan Bayar Utang",
                ttk.Combobox(
                    form_grid, textvariable=self.var_riwayat, values=list(RIWAYAT_OPTIONS.keys()), state="readonly"
                ),
            ),
            (
                "Pekerjaan / Penghasilan",
                ttk.Combobox(
                    form_grid, textvariable=self.var_stabilitas, values=list(STABILITAS_OPTIONS.keys()), state="readonly"
                ),
            ),
            (
                "Kejelasan Kontak",
                ttk.Combobox(
                    form_grid, textvariable=self.var_kontak, values=list(KONTAK_OPTIONS.keys()), state="readonly"
                ),
            ),
        ]

        for idx, (label_text, widget) in enumerate(fields):
            ttk.Label(form_grid, text=label_text, style="Field.TLabel").grid(
                row=idx, column=0, sticky="w", pady=5, padx=(0, 10)
            )
            widget.grid(row=idx, column=1, sticky="ew", pady=5)

    def _build_result_panel(self, parent):
        right = ttk.Frame(parent)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        right.rowconfigure(2, weight=1)

        # Kartu 1: Keputusan Utama
        card_top_border = tk.Frame(right, bg="#E2E8F0", padx=1, pady=1)
        card_top_border.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        card_top = ttk.Frame(card_top_border, style="Card.TFrame", padding=14)
        card_top.pack(fill="both", expand=True)
        card_top.columnconfigure(0, weight=1)

        self.badge_status = tk.Label(
            card_top,
            text="Silakan isi data peminjam lalu klik 'Cek Kelayakan & Hitung'",
            bg="#E2E8F0",
            fg="#334155",
            font=("Segoe UI", 11, "bold"),
            pady=8,
        )
        self.badge_status.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        # Grid metrik ringkas yang mudah dibaca orang awam
        metrics = ttk.Frame(card_top, style="Card.TFrame")
        metrics.grid(row=1, column=0, sticky="ew")
        for col in range(4):
            metrics.columnconfigure(col, weight=1)

        self.lbl_disetujui = self._buat_kotak_metrik(metrics, 0, "Pinjaman Disetujui", "Rp0")
        self.lbl_angsuran = self._buat_kotak_metrik(metrics, 1, "Cicilan per Periode", "Rp0")
        self.lbl_total_bayar = self._buat_kotak_metrik(metrics, 2, "Total Pengembalian", "Rp0")
        self.lbl_talangan = self._buat_kotak_metrik(metrics, 3, "Jaminan / Talangan (10%)", "Rp0")

        self.lbl_penjelasan = tk.Label(
            card_top,
            text="Hasil analisis dan alasan keputusan akan muncul di sini.",
            bg="#FFFFFF",
            fg="#475569",
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_penjelasan.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        card_top.bind("<Configure>", lambda e: self.lbl_penjelasan.configure(wraplength=max(260, e.width - 36)))

        # Kartu 2: Grafik Kondisi Gaji & Cicilan
        chart1_border = tk.Frame(right, bg="#E2E8F0", padx=1, pady=1)
        chart1_border.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        chart1_card = ttk.Frame(chart1_border, style="Card.TFrame", padding=12)
        chart1_card.pack(fill="both", expand=True)
        ttk.Label(chart1_card, text="2. Grafik Pembagian Gaji & Batas Aman Cicilan (40%)", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 6)
        )
        self.canvas_gaji = tk.Canvas(chart1_card, bg="#FFFFFF", highlightthickness=0, height=130)
        self.canvas_gaji.pack(fill="both", expand=True)
        self.canvas_gaji.bind("<Configure>", lambda e: self._gambar_semua_grafik())

        # Kartu 3: Grafik Nilai 4 Aspek Nasabah
        chart2_border = tk.Frame(right, bg="#E2E8F0", padx=1, pady=1)
        chart2_border.grid(row=2, column=0, sticky="nsew")
        chart2_card = ttk.Frame(chart2_border, style="Card.TFrame", padding=12)
        chart2_card.pack(fill="both", expand=True)
        ttk.Label(chart2_card, text="3. Grafik Penilaian 4 Aspek Peminjam", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 6)
        )
        self.canvas_aspek = tk.Canvas(chart2_card, bg="#FFFFFF", highlightthickness=0, height=170)
        self.canvas_aspek.pack(fill="both", expand=True)
        self.canvas_aspek.bind("<Configure>", lambda e: self._gambar_semua_grafik())

    def _buat_kotak_metrik(self, parent, col, judul, nilai_awal):
        box = tk.Frame(parent, bg="#F8FAFC", padx=10, pady=8, highlightbackground="#E2E8F0", highlightthickness=1)
        box.grid(row=0, column=col, sticky="ew", padx=3)
        tk.Label(box, text=judul, bg="#F8FAFC", fg="#64748B", font=("Segoe UI", 8)).pack(anchor="w")
        lbl_nilai = tk.Label(box, text=nilai_awal, bg="#F8FAFC", fg="#0F172A", font=("Segoe UI", 10, "bold"))
        lbl_nilai.pack(anchor="w", pady=(2, 0))
        return lbl_nilai

    def _parse_rupiah(self, raw_value, field_name, allow_zero=True):
        cleaned = raw_value.replace(".", "").replace(",", "").strip()
        if not cleaned:
            raise ValueError(f"{field_name} harus diisi.")
        nilai = float(cleaned)
        if nilai < 0 or (not allow_zero and nilai == 0):
            raise ValueError(f"{field_name} harus lebih besar dari 0.")
        return round(nilai)

    def _proses_evaluasi(self):
        try:
            nama = self.entry_nama.get_value().strip() or "Peminjam"
            pendapatan = self._parse_rupiah(
                self.entry_pendapatan.get_value(), "Gaji / Penghasilan per Bulan", allow_zero=False
            )
            cicilan_raw = self.entry_cicilan.get_value().strip() or "0"
            cicilan = self._parse_rupiah(cicilan_raw, "Cicilan Utang Lain saat Ini", allow_zero=True)
            permintaan = self._parse_rupiah(
                self.entry_permintaan.get_value(), "Jumlah Uang yang Ingin Dipinjam", allow_zero=False
            )
        except ValueError as err:
            messagebox.showerror("Periksa Data Input", str(err))
            return

        bunga = BUNGA_OPTIONS[self.var_bunga.get()]
        opsi_angsuran = ANGSURAN_OPTIONS[self.var_angsuran.get()]
        skor_riwayat = RIWAYAT_OPTIONS[self.var_riwayat.get()]
        skor_stabilitas = STABILITAS_OPTIONS[self.var_stabilitas.get()]
        skor_kontak = KONTAK_OPTIONS[self.var_kontak.get()]
        rasio_persen, skor_rasio = hitung_skor_rasio_utang(pendapatan, cicilan)

        nasabah = Kredit(
            nama_nasabah=nama,
            pendapatan_bulanan=pendapatan,
            cicilan_bulanan=cicilan,
            permintaan_pinjaman=permintaan,
            bunga_bulanan=bunga,
            opsi_angsuran=opsi_angsuran,
            riwayat_pembayaran=skor_riwayat,
            rasio_utang_persen=rasio_persen,
            skor_rasio_utang=skor_rasio,
            stabilitas_pekerjaan=skor_stabilitas,
            validasi_kontak=skor_kontak,
        )

        skor = nasabah.hitung_skor()
        maks_kemampuan = nasabah.pinjaman_maksimal_kemampuan()

        if skor >= 85:
            persentase = 1.0
            pinjaman_skor = round(permintaan * persentase)
            pinjaman_final = min(pinjaman_skor, maks_kemampuan)
        elif 70 <= skor < 85:
            persentase = 0.50 + ((skor - 70) / 14) * 0.20
            pinjaman_skor = round(permintaan * persentase)
            pinjaman_final = min(pinjaman_skor, maks_kemampuan)
        else:
            pinjaman_skor = 0
            pinjaman_final = 0

        if pinjaman_final <= 0:
            total_bunga = 0
            total_bayar = 0
            dana_talangan = 0
            label_angsuran = "Rp0"
            cicilan_baru_bulanan = 0
        else:
            total_bunga = round(pinjaman_final * bunga)
            total_bayar = pinjaman_final + total_bunga
            dana_talangan = round(pinjaman_final * 0.10)
            cicilan_baru_bulanan = total_bayar
            if opsi_angsuran == "harian":
                label_angsuran = f"Rp{round(total_bayar / 30):,}/hari"
            elif opsi_angsuran == "mingguan":
                label_angsuran = f"Rp{round(total_bayar / 4):,}/minggu"
            else:
                label_angsuran = f"Rp{total_bayar:,}/bulan"

        # Update Badge & Penjelasan ramah awam
        if skor < 70:
            self.badge_status.configure(text=f"TIDAK DAPAT DISETUJUI (Nilai: {skor}/100)", bg="#FEE2E2", fg="#991B1B")
            penjelasan = (
                f"Halo {nama}, nilai kelayakan saat ini ({skor}/100) masih di bawah batas minimal 70. "
                f"Disarankan mengurangi cicilan utang lain atau memperbaiki riwayat pembayaran."
            )
        elif pinjaman_final <= 0:
            self.badge_status.configure(text="TIDAK DAPAT DISETUJUI (Cicilan Melebihi Batas)", bg="#FEE2E2", fg="#991B1B")
            penjelasan = (
                f"Nilai kelayakan baik ({skor}/100), namun cicilan utang saat ini sudah mencapai/melebihi "
                f"batas aman 40% gaji (Rp{nasabah.batas_cicilan_maksimal():,}/bulan)."
            )
        elif skor >= 85 and pinjaman_final == pinjaman_skor:
            self.badge_status.configure(text=f"DISETUJUI PENUH (Nilai: {skor}/100)", bg="#DCFCE7", fg="#166534")
            penjelasan = (
                f"Selamat {nama}! Pengajuan disetujui 100% karena kondisi keuangan sehat dan riwayat baik. "
                f"Bunga {bunga * 100:.0f}% (Rp{total_bunga:,})."
            )
        else:
            self.badge_status.configure(text=f"DISETUJUI SEBAGIAN (Nilai: {skor}/100)", bg="#FEF3C7", fg="#92400E")
            alasan = (
                "nilai kelayakan cukup baik (rentang 70-84)"
                if pinjaman_final == pinjaman_skor
                else "disesuaikan agar total cicilan tidak melebihi batas aman 40% gaji"
            )
            penjelasan = (
                f"Pengajuan untuk {nama} disetujui sebesar Rp{pinjaman_final:,} ({alasan}). "
                f"Bunga {bunga * 100:.0f}% (Rp{total_bunga:,})."
            )

        self.lbl_disetujui.configure(text=f"Rp{pinjaman_final:,}")
        self.lbl_angsuran.configure(text=label_angsuran)
        self.lbl_total_bayar.configure(text=f"Rp{total_bayar:,}")
        self.lbl_talangan.configure(text=f"Rp{dana_talangan:,}")
        self.lbl_penjelasan.configure(text=penjelasan)

        self._last_result = {
            "pendapatan": pendapatan,
            "cicilan_lama": cicilan,
            "cicilan_baru": cicilan_baru_bulanan,
            "skor_riwayat": skor_riwayat,
            "skor_rasio": skor_rasio,
            "skor_stabilitas": skor_stabilitas,
            "skor_kontak": skor_kontak,
        }
        self._gambar_semua_grafik()

    def _gambar_semua_grafik(self):
        self._gambar_grafik_gaji()
        self._gambar_grafik_aspek()

    def _gambar_grafik_gaji(self):
        c = self.canvas_gaji
        c.delete("all")
        w = max(c.winfo_width(), 300)
        h = max(c.winfo_height(), 120)

        if not self._last_result:
            c.create_text(w / 2, h / 2, text="Grafik pembagian gaji akan tampil setelah dihitung.", fill="#94A3B8", font=("Segoe UI", 9))
            return

        gaji = self._last_result["pendapatan"]
        lama = self._last_result["cicilan_lama"]
        baru = self._last_result["cicilan_baru"]
        total_cicilan = lama + baru
        sisa = max(0, gaji - total_cicilan)

        pad_x = 16
        bar_w = w - pad_x * 2
        bar_y1 = 36
        bar_y2 = 72
        skala = max(gaji, total_cicilan)

        w_lama = (lama / skala) * bar_w
        w_baru = (baru / skala) * bar_w
        w_sisa = (sisa / skala) * bar_w

        x = pad_x
        if w_lama > 0:
            c.create_rectangle(x, bar_y1, x + w_lama, bar_y2, fill="#F59E0B", outline="")
            x += w_lama
        if w_baru > 0:
            c.create_rectangle(x, bar_y1, x + w_baru, bar_y2, fill="#2563EB", outline="")
            x += w_baru
        if w_sisa > 0:
            c.create_rectangle(x, bar_y1, x + w_sisa, bar_y2, fill="#10B981", outline="")

        # Garis batas aman 40% dari gaji
        x_aman = pad_x + ((gaji * 0.40) / skala) * bar_w
        c.create_line(x_aman, bar_y1 - 10, x_aman, bar_y2 + 10, fill="#DC2626", width=2, dash=(4, 3))
        c.create_text(x_aman, bar_y1 - 18, text="Batas Aman 40%", fill="#DC2626", font=("Segoe UI", 8, "bold"))

        # Legenda sederhana di bawah batang
        y_leg = bar_y2 + 24
        items = [
            ("#F59E0B", f"Cicilan Lama: Rp{lama:,}"),
            ("#2563EB", f"Cicilan Baru: Rp{baru:,}"),
            ("#10B981", f"Sisa Gaji: Rp{sisa:,}"),
        ]
        lx = pad_x
        for warna, teks in items:
            c.create_rectangle(lx, y_leg - 5, lx + 10, y_leg + 5, fill=warna, outline="")
            c.create_text(lx + 15, y_leg, text=teks, anchor="w", fill="#334155", font=("Segoe UI", 8))
            lx += max(155, bar_w / 3)

    def _gambar_grafik_aspek(self):
        c = self.canvas_aspek
        c.delete("all")
        w = max(c.winfo_width(), 300)
        h = max(c.winfo_height(), 150)

        if not self._last_result:
            c.create_text(w / 2, h / 2, text="Grafik nilai 4 aspek peminjam akan tampil setelah dihitung.", fill="#94A3B8", font=("Segoe UI", 9))
            return

        aspek = [
            ("Kebiasaan Bayar", self._last_result["skor_riwayat"], 50),
            ("Beban Utang", self._last_result["skor_rasio"], 30),
            ("Pekerjaan", self._last_result["skor_stabilitas"], 15),
            ("Kejelasan Kontak", self._last_result["skor_kontak"], 5),
        ]

        label_w = 135
        right_pad = 65
        bar_max_w = max(60, w - label_w - right_pad)
        row_h = max(28, (h - 20) / len(aspek))

        for i, (nama, nilai, maks) in enumerate(aspek):
            persen = (nilai / maks) * 100 if maks > 0 else 0
            cy = 16 + i * row_h + row_h / 2
            y1 = cy - 9
            y2 = cy + 9

            if persen >= 80:
                warna = "#16A34A"
            elif persen >= 50:
                warna = "#F59E0B"
            else:
                warna = "#DC2626"

            c.create_text(10, cy, text=nama, anchor="w", fill="#1E293B", font=("Segoe UI", 9))
            c.create_rectangle(label_w, y1, label_w + bar_max_w, y2, fill="#E2E8F0", outline="")
            isi_w = (persen / 100) * bar_max_w
            if isi_w > 0:
                c.create_rectangle(label_w, y1, label_w + isi_w, y2, fill=warna, outline="")
            c.create_text(label_w + bar_max_w + 8, cy, text=f"{persen:.0f}%", anchor="w", fill="#334155", font=("Segoe UI", 9, "bold"))

    def _reset_form(self):
        self.entry_nama.reset()
        self.entry_pendapatan.reset()
        self.entry_cicilan.reset()
        self.entry_permintaan.reset()
        self.var_bunga.set("15% per bulan (Standar)")
        self.var_angsuran.set("Setiap Minggu (4 minggu)")
        self.var_riwayat.set(list(RIWAYAT_OPTIONS.keys())[0])
        self.var_stabilitas.set(list(STABILITAS_OPTIONS.keys())[0])
        self.var_kontak.set(list(KONTAK_OPTIONS.keys())[0])

        self.badge_status.configure(
            text="Silakan isi data peminjam lalu klik 'Cek Kelayakan & Hitung'", bg="#E2E8F0", fg="#334155"
        )
        self.lbl_disetujui.configure(text="Rp0")
        self.lbl_angsuran.configure(text="Rp0")
        self.lbl_total_bayar.configure(text="Rp0")
        self.lbl_talangan.configure(text="Rp0")
        self.lbl_penjelasan.configure(text="Hasil analisis dan alasan keputusan akan muncul di sini.")
        self._last_result = None
        self._gambar_semua_grafik()


def jalankan_aplikasi():
    app = AplikasiKredit()
    app.mainloop()
