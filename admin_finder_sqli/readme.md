# SQLI + ADMFIND

Tool Python untuk **menemukan panel admin** dan **menguji SQL injection (UNION-based)** pada parameter numerik, lalu mengekstrak metadata database jika terkonfirmasi vulnerable.

- **Versi** : 1.3
- **Author** : Trix Cyrus
- **Lisensi** : Copyright © 2024 Trixsec Org

> ⚠️ **Peringatan**: Tool ini hanya boleh digunakan pada sistem yang Anda miliki atau yang Anda punya izin tertulis untuk menguji. Penggunaan tanpa izin melanggar hukum.

---

## 1. Fitur

- **Admin Finder**
  - Uji wordlist path admin per host.
  - Deteksi panel login via input password, judul halaman, atau `401 + WWW-Authenticate`.
  - Baseline fingerprint untuk hindari false positive dari halaman 404 / catch-all.
  - **Hanya 1 panel yang dilaporkan per host** — diambil berdasarkan urutan wordlist (path paling atas yang valid).

- **SQL Injection**
  - Crawl cepat untuk menemukan URL dengan parameter numerik.
  - Deteksi error-based dan konfirmasi via UNION.
  - Deteksi WAF / blokir (HTTP 403, 406, 407, 429, 451).
  - Dump metadata database lewat payload DIOS:
    - `database()`, `version()`, `user()`, `@@hostname`
    - Daftar `table.column` dari `information_schema`

- **Rate Limiting** per host (default 5 req/detik).
- **Multi-host paralel** dengan `ThreadPoolExecutor`.
- **Multi-thread per host** untuk admin finder.

---

## 2. Persyaratan

- **Python** 3.9 atau lebih baru
  (butuh `ThreadPoolExecutor.shutdown(cancel_futures=True)`)

- **Library Python**:

  ```bash
  pip install requests beautifulsoup4 colorama termcolor urllib3
  ```

- **File wordlist** path admin (default: `wordlist/admin_paths.txt`)

  Contoh isi:
  ```
  /admin
  /admin.php
  /admin/login.php
  /administrator
  /backend
  /cp
  /login
  /wp-admin
  ```

---

## 3. Struktur File

```
.
├── admin_finder_sqli.py          # script utama
├── list.txt                      # daftar host target (default)
├── wordlist/
│   └── admin_paths.txt           # wordlist path admin
├── results_admin_finder.txt      # hasil otomatis (output)
└── {host}.txt                    # hasil per host VULN (output)
```

---

## 4. Format `list.txt`

Satu host per baris. **Tanpa** `http://` atau `https://`.

```text
example.com
example.com:8010
sub.example.co.id
# baris komentar diabaikan
192.168.1.10:8080
```

Format yang didukung:
- `host`
- `host:port`
- Baris kosong diabaikan
- Baris mulai `#` diabaikan

Format **tidak** didukung (akan ditolak sebagai invalid):
- URL lengkap: `https://example.com/path`
- Path di belakang host: `example.com/admin`
- Query string: `example.com/?id=1`

---

## 5. Cara Pakai

### 5.1 Dasar

```bash
python admin_finder_sqli.py
```

Menjalankan dengan default:
- `--list list.txt`
- `--hosts 5`
- `--path-threads 5`
- `--rate 5`
- `--paths wordlist/admin_paths.txt`

### 5.2 Dengan argumen

```bash
python admin_finder_sqli.py --list targets.txt --hosts 10 --path-threads 5 --rate 3
```

### 5.3 Verbose (tampilkan semua URL yang diuji)

```bash
python admin_finder_sqli.py --verbose
```

### 5.4 Cek update

```bash
python admin_finder_sqli.py --check-updates
```

---

## 6. Argumen CLI

| Argumen | Alias | Default | Deskripsi |
|---------|-------|---------|-----------|
| `--list` | `-l` | `list.txt` | File daftar host |
| `--hosts` | `-H` | `5` | Jumlah host paralel (1–200) |
| `--path-threads` | `-pt` | `5` | Worker wordlist per host (1–200) |
| `--rate` | `-r` | `5.0` | Batas req/detik per host (`0` = tanpa batas) |
| `--paths` | `-p` | `wordlist/admin_paths.txt` | File wordlist path admin |
| `--check-updates` | `-cu` | — | Cek versi terbaru lalu keluar |
| `--verbose` | `-v` | — | Tampilkan setiap URL yang diuji |

> **Tips**: kalau target membalas `444` atau memblokir koneksi, turunkan `--rate` (mis. `--rate 2`) atau kurangi `--path-threads`.

---

## 7. Alur Kerja

Per host:

1. **Resolve** — coba `https://host`, `https://www.host`, `http://host`, `http://www.host`.
2. **Admin Finder**
   - Fingerprint baseline (2 request ke path acak).
   - Uji wordlist path admin paralel.
   - Simpan **satu** panel valid berdasarkan urutan wordlist.
3. **SQLi** (hanya jika panel admin ditemukan)
   - Crawl halaman untuk cari parameter numerik.
   - Untuk tiap parameter numerik, coba konteks `'` (string) dan `numeric`.
   - Deteksi error-based → tentukan jumlah kolom via `ORDER BY` → temukan kolom tampil → verifikasi UNION `user()`.
   - Jika VULN, jalankan DIOS untuk dump metadata.
4. **Output** — tulis ke console + file.

> Jika panel admin **tidak** ditemukan, SQLi **tidak** dijalankan.
> Jika panel admin ditemukan tetapi tidak ada parameter numerik atau tidak VULN, host hanya masuk `results_admin_finder.txt`.

---

## 8. Output

### 8.1 Console

Banner, log resolve, log FOUND panel, status SQLi (spinner/paralel), blok VULNERABLE, dan ringkasan.

Contoh blok VULN:

```
  ██████  VULNERABLE  ██████
  DB User : root@localhost
  URL     : https://example.com/product.php?id=1%27+union+select+...
```

Contoh ringkasan:

```
[INFO] Ringkasan:
  VULN + panel : 1
    - example.com (file: example.com.txt)
  Panel saja   : 2
    - site-a.com
    - site-b.com
  Dilewati     : 3
[INFO] Admin results: results_admin_finder.txt
[INFO] Scanning complete.
```

### 8.2 `results_admin_finder.txt`

Selalu dibuat (jika tool berhasil sampai scanning). Format:

```
# SQLI + ADMFIND v1.3
# waktu   : 2026-12-12 15:30:45
# hosts   : 5
# paths   : wordlist/admin_paths.txt (664 path)
# rate    : 5.0 req/s per-host
# target  : 10

https://example.com/admin

https://site-a.com/login

https://site-b.com/cp
```

- Maksimal **1 URL per host** (sesuai urutan wordlist).
- Host tanpa panel tidak ditulis.
- Pemisah antar host: 1 baris kosong.

### 8.3 `{host}.txt` (per host VULN)

Dibuat **hanya** untuk host yang terkonfirmasi vulnerable. Nama file diambil dari host, `:` diganti `_`, `www.` dihapus.

Contoh:

```
VULN => root@localhost
URL  : https://example.com/product.php?id=1%27+union+select+...
CTX  : string

=== DIOS DUMP (payload #1) ===
URL: https://example.com/product.php?id=1%27+union+select+...

=== ADMIN LOGIN ===
https://example.com/admin

database_name
5.7.44
root@localhost
web-server
users.id
users.username
users.password
...
=== END ===
```

Jika DIOS gagal, hanya ada bagian `ADMIN LOGIN`.

---

## 9. Batasan

- Hanya mendeteksi SQLi **UNION-based** pada **parameter numerik** di URL (GET).
- Tidak mendeteksi SQLi di POST body, header, atau cookie.
- Hanya mengekstrak metadata database (bukan dump isi tabel).
- Payload DIOS dioptimalkan untuk MySQL/MariaDB.
- Baseline fingerprint bisa false positive pada situs dengan konten acak per request.

---

## 10. Troubleshooting

| Gejala | Solusi |
|--------|--------|
| `Admin paths file not found` | Pastikan `wordlist/admin_paths.txt` ada di path yang diberikan |
| `Wordlist kosong` | File wordlist hanya berisi komentar / baris kosong |
| `Tidak ada target valid` | Cek format `list.txt` (tanpa `http://`) |
| Target terlihat `blocked` | Turunkan `--rate`, kurangi `--path-threads` |
| Panel admin tidak terdeteksi | Tambah path di wordlist, atau cek manual — bisa jadi panel pakai JS |
| SQLi tidak terkonfirmasi padahal manual bisa | Cek `--verbose`; bisa crawl gagal, WAF aktif, atau `TIMEOUT` terlalu pendek |
| Terlalu banyak false positive | Cek log `catch-all` di console; naikkan `--rate` bila perlu |

---

## 11. Etika & Legal

- **Jangan** scan target tanpa izin tertulis.
- **Jangan** gunakan untuk aktivitas ilegal.
- Tool ini dibuat untuk keperluan audit keamanan dan pembelajaran.
- Penulis tidak bertanggung jawab atas penyalahgunaan.

---

## 12. Lisensi

```
Copyright © 2024 Trixsec Org
Author: Trix Cyrus
```

Gunakan dengan bijak. Kontribusi dan laporan bug dipersilakan lewat repo upstream.

## Dorking FOFA

is_domain="true" && (icon_hash!="1198047028" || icon_hash!="530492348") && (body="/post.php?id=" || body="/detail.php?id=" || body="/view.php?id=") && body!="/wp-content/" && country!="CN"