
#!/usr/bin/env python3
"""
filter_link.py - Filter baris link berdasarkan kata kunci (logika OR, case-sensitive).

Cara pakai:
    python filter_link.py <link-input1.txt> <kata1> [kata2] [kata3] ...

Contoh:
    python filter_link.py daftar.txt arif
    python filter_link.py daftar.txt arif budi candra

Sebuah baris lolos filter jika mengandung SALAH SATU kata yang ditentukan
(logika OR). Pencarian bersifat case-sensitive ('arif' != 'Arif').

Hasil ditulis ke file baru: <nama_input>_filtered.txt di folder yang sama.
"""

import sys
import os


def main():
    # --- Validasi argumen ---
    if len(sys.argv) < 3:
        print("Penggunaan: python filter_link.py <file_input.txt> <kata1> [kata2] ...")
        print("Contoh    : python filter_link.py daftar.txt arif budi")
        sys.exit(1)

    input_path = sys.argv[1]
    keywords = sys.argv[2:]  # semua argumen setelah nama file = daftar kata

    if not os.path.isfile(input_path):
        print(f"File tidak ditemukan: {input_path}")
        sys.exit(1)

    # --- Nama file output otomatis: <nama>_filtered<ext> ---
    folder = os.path.dirname(input_path)
    base = os.path.basename(input_path)
    name, ext = os.path.splitext(base)
    if not ext:
        ext = ".txt"
    output_path = os.path.join(folder, f"{name}_filtered{ext}")

    # --- Proses baris per baris (hemat memori untuk file puluhan ribu baris) ---
    total = 0
    cocok = 0

    with open(input_path, "r", encoding="utf-8", errors="replace") as fin, \
         open(output_path, "w", encoding="utf-8") as fout:
        for line in fin:
            total += 1
            # cek apakah baris mengandung salah satu kata (OR, case-sensitive)
            if any(kw in line for kw in keywords):
                fout.write(line)
                cocok += 1

    # --- Laporan ---
    print("Selesai.")
    print(f"  Kata kunci : {', '.join(keywords)}  (logika OR, case-sensitive)")
    print(f"  Dibaca     : {total} baris")
    print(f"  Cocok      : {cocok} baris")
    print(f"  Output     : {output_path}")


if __name__ == "__main__":
    main()