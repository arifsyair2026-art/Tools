# 🚀 Auto Upload & Security Scanner Tool

Tool berbasis Python ini dibuat untuk dua tujuan utama:
1. **Auto Upload Operasional:** Mengunggah file konten secara otomatis ke panel admin website.
2. **Security Assessment:** Menguji kerentanan *File Upload* (khususnya *Remote Code Execution*/RCE) pada target yang diizinkan.

## ⚠️ DISCLAIMER (PENTING)
Tool ini hanya boleh digunakan untuk **pengujian keamanan pada aset/website yang Anda miliki sendiri** atau yang telah memberikan izin tertulis (Authorized Penetration Testing). Penyalahgunaan tool ini untuk menyerang target tanpa izin adalah tindakan ilegal.

---

## 📋 Prasyarat (Requirements)
- **Python 3.10+**
- **Git**
- Koneksi internet (untuk mengunduh dependensi dan browser Playwright).

## 🛠️ Instalasi (Bootstrap)

Buka terminal/Command Prompt dan jalankan perintah berikut:

```bash
# 1. Clone repository (jika belum)
git clone https://github.com/arifsyair2026-art/Tools.git
cd Tools/auto_upload

# 2. Buat Virtual Environment
python -m venv .venv

# 3. Aktifkan Virtual Environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 4. Install dependensi Python
pip install -r requirements.txt

# 5. Install browser Chromium untuk Playwright (Bypass JS Wall)
playwright install chromium