# Panduan Reproduksi Bersih (Clean-Clone Reproduction)

Instruksi pengujian independen untuk mereproduksi seluruh artefak proyek Pusaka3D (Modul 5) dari repositori bersih (*fresh clone*).

---

## 1. Prasyarat Lingkungan (Environment Prerequisites)
- Python 3.10+ (Diuji pada Python 3.13.7, Windows 11 x64)
- Git terpasang pada sistem PATH
- Koneksi internet (untuk memuat library WebGL `<model-viewer>` dari CDN jsdelivr saat pertama kali membuka browser)

---

## 2. Urutan Perintah Eksekusi Bersih

### Langkah 1: Kloning Repositori
```bash
git clone https://github.com/<username>/<repo_name>.git pusaka3d_clean
cd pusaka3d_clean
```

### Langkah 2: Instalasi Dependensi
```bash
pip install -r requirements.txt
# Opsional (untuk pengujian headless browser otomatis):
pip install playwright && python -m playwright install chromium
```

### Langkah 3: Verifikasi Seluruh Unit Test (20 Checks)
```bash
python tests.py
```
*Ekspektasi keluaran:* `ALL CHECKS PASSED (20 ok)`.

### Langkah 4: Regenerasi Model 3D Metrik dan Metadata Hotspot
```bash
cd ar_app
python make_temple_glb.py
cd ..
```
*Ekspektasi keluaran:*
- `wrote ar_app/assets/pusaka_temple.glb (9.4 KB)`
- `wrote ar_app/assets/hotspots.json (5 hotspots)`

### Langkah 5: Menjalankan Server Lokal AR App
```bash
python -m http.server 8743 --directory ar_app
```
Buka browser pada: `http://localhost:8743/index.html`.

### Langkah 6: Verifikasi Headless Browser Otomatis
Pada terminal terpisah:
```bash
python ar_app/verify_ar_app.py http://localhost:8743
```
*Ekspektasi keluaran:* `ALL CHECKS PASSED (10 ok)`.

### Langkah 7: Pengujian AR pada Perangkat Fisik Nyata
1. Pastikan repositori telah terpublikasi pada URL HTTPS (GitHub Pages).
2. Buka URL HTTPS menggunakan browser ponsel (Google Chrome pada Android atau Safari pada iOS).
3. Ketuk tombol **"View in your space"** (atau ikon kubus AR).
4. Arahkan kamera ke lantai atau meja datar hingga model candi menempel pada permukaan fisik dengan skala wajar (tinggi terukur 0.42 m).
