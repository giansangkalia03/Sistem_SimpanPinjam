import sys

from evaluasi import input_data_kredit


def main_cli():
    """Menjalankan mode terminal (CLI) jika dijalankan dengan argumen --cli."""
    print("=== Sistem Penilaian Kredit & Simulasi Pinjaman ===")
    while True:
        nasabah = input_data_kredit()
        print("\n=== Hasil Penilaian ===")
        print(nasabah.ringkasan_data())
        print(nasabah.keputusan_pinjaman())

        ulang = input("\nApakah Anda ingin menilai nasabah lain? (y/n): ").strip().lower()
        if ulang != "y":
            print("\nTerima kasih telah menggunakan sistem penilaian kredit!")
            break


if __name__ == "__main__":
    if "--cli" in sys.argv:
        main_cli()
    else:
        from ui_app import jalankan_aplikasi

        jalankan_aplikasi()
