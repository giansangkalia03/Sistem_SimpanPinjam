def parse_rupiah(raw_value, field_name="Nilai", allow_zero=True):
    """Mengubah teks rupiah menjadi integer. Satu parser untuk CLI dan GUI."""
    cleaned = str(raw_value).replace(".", "").replace(",", "").strip()
    if not cleaned:
        raise ValueError(f"{field_name} harus diisi.")
    try:
        nilai = float(cleaned)
    except ValueError:
        raise ValueError(f"{field_name} harus berupa angka yang valid.") from None
    if nilai < 0:
        raise ValueError(f"{field_name} tidak boleh negatif.")
    if not allow_zero and nilai == 0:
        raise ValueError(f"{field_name} harus lebih besar dari 0.")
    return round(nilai)


def parse_persen_bulanan(raw_value, field_name="Bunga"):
    """Mengubah persen bulat 0-100 menjadi desimal. Contoh: '7' -> 0.07."""
    cleaned = str(raw_value).replace(",", ".").strip()
    if not cleaned:
        raise ValueError(f"{field_name} harus diisi.")
    try:
        nilai = int(cleaned)
    except ValueError:
        raise ValueError(f"{field_name} harus bilangan bulat, contoh: 7.") from None
    if nilai < 0:
        raise ValueError(f"{field_name} tidak boleh negatif.")
    if nilai > 100:
        raise ValueError(f"{field_name} maksimal 100%.")
    return round(nilai / 100, 4)


def input_angka_valid(prompt, min_val=0.0, allow_zero=True):
    """Meminta input numerik dengan validasi batas minimum."""
    while True:
        cleaned = input(prompt).strip()
        try:
            nilai = parse_rupiah(cleaned, "Input", allow_zero=allow_zero)
        except ValueError as err:
            print(str(err))
            continue
        if nilai < min_val:
            batas = f"> {min_val}"
            print(f"Input tidak valid. Nilai harus {batas}.")
            continue
        return nilai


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
