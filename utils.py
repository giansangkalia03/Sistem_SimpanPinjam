def input_angka_valid(prompt, min_val=0.0, allow_zero=True):
    """Meminta input numerik dengan validasi batas minimum."""
    while True:
        try:
            nilai = float(input(prompt).replace(".", "").replace(",", "").strip())
            if nilai < min_val or (not allow_zero and nilai == 0):
                batas = f"> {min_val}" if not allow_zero else f">= {min_val}"
                print(f"Input tidak valid. Nilai harus {batas}.")
                continue
            return nilai
        except ValueError:
            print("Input harus berupa angka yang valid.")


def pilih_opsi(judul, opsi_list, mapping, default_skor=0):
    """Menampilkan menu pilihan kategori dan mengembalikan skor sesuai mapping."""
    print(f"\n{judul}")
    for baris in opsi_list:
        print(baris)
    pilihan = input("Pilih kategori (1/2/3): ").strip()
    if pilihan in mapping:
        return mapping[pilihan]
    print(f"Input tidak valid. Menggunakan skor default: {default_skor}.")
    return default_skor
