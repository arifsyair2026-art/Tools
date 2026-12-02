
from pathlib import Path

# Folder tempat file TXT berada
# folder = Path(r"C:\Users\arif-maulana\Documents\BDKR")
folder = Path(r"C:\Users\USER\Documents\Tools\Filter shell\daftar-shell")


# Nama file TXT yang akan dibagi
nama_file = "boxed-2210.txt"  # Ganti dengan nama file TXT Anda

file_input = folder / nama_file
folder_output = folder / "hasil_split"

# Ukuran maksimal setiap bagian: 500 MB (desimal)
ukuran_bagian = 50 * 1000 * 1000

def split_file():
    if not file_input.exists():
        print(f"File tidak ditemukan: {file_input}")
        return

    folder_output.mkdir(parents=True, exist_ok=True)

    nomor_bagian = 1
    ukuran_saat_ini = 0

    file_output = None

    try:
        with file_input.open("rb") as sumber:
            while True:
                # Baca per 1 MB agar hemat RAM
                data = sumber.read(1 * 1024 * 1024)

                if not data:
                    break

                posisi = 0

                while posisi < len(data):
                    if file_output is None:
                        path_output = folder_output / (
                            f"part_{nomor_bagian:03}.txt"
                        )
                        file_output = path_output.open("wb")
                        ukuran_saat_ini = 0
                        print(f"Membuat: {path_output.name}")

                    sisa = ukuran_bagian - ukuran_saat_ini
                    potongan = data[posisi:posisi + sisa]

                    file_output.write(potongan)
                    ukuran_saat_ini += len(potongan)
                    posisi += len(potongan)

                    if ukuran_saat_ini >= ukuran_bagian:
                        file_output.close()
                        file_output = None
                        nomor_bagian += 1

        print("\nProses split selesai.")
        print(f"Jumlah bagian: {nomor_bagian - 1 if ukuran_saat_ini == 0 else nomor_bagian}")
        print(f"Lokasi hasil: {folder_output}")

    finally:
        if file_output is not None:
            file_output.close()


if __name__ == "__main__":
    split_file()
