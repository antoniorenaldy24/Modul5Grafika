# Module 5 — AI Graphics: NeRF, World Models & AR (Pusaka3D)

> **Mata Kuliah:** Grafika Komputer (`25MP7716G030`), S1 Informatika, Universitas Muhammadiyah Surabaya  
> **Proyek:** *Pusaka3D* — Modul 5 (Capstone Dry Run; Mengintegrasikan Modul 1–4)  
> **Host Eksekusi Aktual:** Windows 11 (NT 10.0.26300.0, AMD64), Python 3.13.7, NumPy 2.2.2, pygltflib 1.16.5, Playwright 1.65.2 (Chromium headless shell v1255)

Repositori ini memuat implementasi lengkap dan terverifikasi untuk Praktikum Modul 5:
- **Pinhole Camera Ray Generator** & **Front-to-Back Volume Compositing** (NumPy murni dari nol).
- **Differentiable Volume Renderer** dengan grid voxel analitik dan rantai turunan backward pass hitung tangan terverifikasi terhadap *central finite difference*.
- **Eksperimen Diagnose-and-Fix** (kegagalan rekonstruksi 2-view vs perbaikan sebaran 8-view).
- **Eksperimen Pitfall:** Sapuan inisialisasi $\sigma_\text{raw}$ (crushed-gradient) dan pemulihan sudut kamera ke-3 (*intermediate view*).
- **Pusaka3D AR Explainer:** Aplikasi web Augmented Reality interaktif berbasis `<model-viewer>` dan WebXR Device API dengan 5 hotspot edukasi bilingual, mode kuis, perbaikan pergantian bahasa dinamis, dan workflow otomatis GitHub Pages.

---

## 1. Panduan Perintah Cepat (Quick Start)

Jalankan perintah berikut langsung dari direktori akar repositori (`PROJECT_ROOT`):

```bash
# 1. Instalasi dependensi
python -m pip install -r requirements.txt
# Opsional (verifikasi otomatis headless browser):
python -m pip install playwright && python -m playwright install chromium

# 2. Lab 1 — Pinhole Ray Generator & Linter Provenance
python ray_generator.py             # E1: Ray ruang kamera untuk piksel (400, 240)
python lab1_my_pixel_ray.py         # Perhitungan ray untuk kamera ponsel pengguna
python check_provenance.py          # Linter otomatis integritas lisensi & provenance

# 3. Lab 2 — Volume Rendering, Verifikasi Gradien & NeRF Toy
python volume_render.py             # E2: Compositing 3 sampel front-to-back
python capture.py                   # Render 8 view sintetis adegan ke data/pusaka_capture/
python fit_nerf_toy.py              # Pelatihan grid voxel 12^3 pada 8 view (novel-view PSNR)
python lab2_break_gradient.py       # Eksperimen "break-it-on-purpose" (memastikan tes punya gigi)
python nerf_bug.py                  # Diagnose-and-fix: 2 view berdekatan vs 8 view tersebar
python lab2_sigma_init_sweep.py     # Sapuan inisialisasi sigma_raw (-5.0 s.d. +2.0)
python lab2_third_view.py           # Sapuan pemulihan sudut kamera ke-3

# 4. Pengujian Regresi Lengkap (20 Pemeriksaan)
python tests.py                     # Seluruh 20 pemeriksaan unit test (ALL CHECKS PASSED)

# 5. Lab 3 — Pusaka3D AR Explainer
cd ar_app
python make_temple_glb.py           # Membangun assets/pusaka_temple.glb + assets/hotspots.json
python -m http.server 8743          # Menjalankan server HTTP lokal
# Buka http://localhost:8743/index.html di browser desktop atau browser ponsel

# 6. Verifikasi Otomatis Headless Browser AR App
python verify_ar_app.py http://localhost:8743   # Verifikasi 10 pemeriksaan Playwright
```

---

## 2. Struktur Repositori Nyata

```
Module5/
├── .github/workflows/pages.yml      # CI/CD otomatis publikasi AR App ke GitHub Pages
├── .gitignore                       # Mengabaikan __pycache__/, *.pyc, dan out/
├── README.md                        # Dokumentasi teknis, instruksi, dan baris verifikasi
├── decision_log.md                  # Log keputusan desain (DL-001 s.d. DL-011)
├── changelog.md                     # Catatan kronologis perubahan kode dan eksperimen
├── viva_notes.md                    # Panduan persiapan sidang lisan (viva walk-through)
├── reproduce_from_clean.md          # Panduan replikasi dari clean clone
├── requirements.txt                 # Dependensi Python (numpy, pygltflib, matplotlib, playwright)
├── ray_generator.py                 # Inversi proyeksi pinhole (E1)
├── lab1_my_pixel_ray.py             # Skrip perhitungan ray ponsel pengguna (Lab 1.4)
├── check_provenance.py              # Linter otomatis kelengkapan metadata provenance (Lab 1.5c)
├── volume_render.py                 # Volume rendering compositing front-to-back (E2)
├── nerf_toy.py                      # Renderer diferensiabel toy NeRF + bentuk adegan baru + sigma_init
├── capture.py                       # Generator 8 view kamera ring sintetis
├── fit_nerf_toy.py                  # Pelatihan grid voxel 12^3 (PSNR train & novel)
├── nerf_bug.py                      # Eksperimen perbaikan cakupan sudut pandang (2 vs 8 view)
├── lab2_break_gradient.py           # Skrip uji gradien "break-it-on-purpose"
├── lab2_sigma_init_sweep.py         # Skrip analisis dampak inisialisasi sigma_raw
├── lab2_third_view.py               # Skrip evaluasi pemulihan view ke-3
├── tests.py                         # Test suite komprehensif (20 pemeriksaan validasi)
├── data/
│   ├── pusaka_capture/             # 8 view PPM sintetis + poses.json (adegan dengan bentuk baru)
│   └── pusaka_capture_baseline/    # Salinan snapshot capture baseline asli
├── evidence/                        # Folder bukti numerik dan transkrip pengujian aktual
│   ├── baseline/                   # Transkrip eksekusi sebelum modifikasi
│   ├── lab1/                       # Bukti toolchain dan komputasi ray ponsel
│   ├── lab2/                       # Bukti E1/E2, break-gradient, sweep CSV, dan PPM
│   └── lab3/                       # Bukti verifikasi AR app, sweep oklusi, dan clean-clone
├── laporan/
│   ├── 01_preliminary_study.md     # Tugas pendahuluan Q1–Q5 lengkap dengan rumus KaTeX
│   ├── 02_laporan_analisis.md      # Laporan analisis terstruktur Modul 5 (A1–A5)
│   └── prediksi_oklusi.md          # Komitmen prediksi oklusi tertulis sebelum pengujian
└── ar_app/
    ├── index.html                  # Antarmuka AR Explainer (<model-viewer> v3.5.0)
    ├── app.js                      # Logika injeksi hotspot, panel bilingual, perbaikan D3, dan kuis
    ├── style.css                   # Tata letak responsif dan transisi opasitas oklusi
    ├── make_temple_glb.py          # Generator deterministik model glTF/GLB metrik dan hotspot
    ├── verify_ar_app.py            # Pengujian otomatis headless Chromium (Playwright)
    ├── lab3_occlusion_test.py      # Pengujian sudut oklusi model-viewer
    ├── assets/
    │   ├── pusaka_temple.glb       # Model candi metrik (0.24 x 0.42 x 0.24 meter, 9.4 KB)
    │   └── hotspots.json           # Metadata 5 titik anotasi budaya bilingual
    └── screenshots/                # Tangkapan layar referensi asli bawaan pembuat modul
```

---

## 3. Provenance & License

Mengacu pada insiden protes ArtStation (Desember 2022) dan kontroversi ekstraksi data 3D patung dada Nefertiti (2016), seluruh aset digital dalam proyek ini didokumentasikan asal-usul, konsen, dan atribusi hak ciptanya secara transparan:

- **Asset:** `ar_app/assets/pusaka_temple.glb` & `ar_app/assets/hotspots.json`
- **Source / Author:** Generated procedurally by `ar_app/make_temple_glb.py` (Course starter, Computer Graphics Module 5, Universitas Muhammadiyah Surabaya)
- **License:** CC0-Equivalent (Public Domain Educational Course Material)
- **AI-generated:** No; model mesh dibangun murni melalui operasi matematika ekstrusi koordinat poligon Python (`pygltflib`)
- **Captured-with / How Made:** Procedural Python script synthesizing 6 box/pyramid primitives calibrated in real-world metric units (bounding box: $0.24 \times 0.42 \times 0.24\text{ m}$, total height: $0.42\text{ m}$)
- **Content Sources (Hotspots):** Dokumentasi arsitektur candi Hindu-Buddha Jawa Kuno (Struktur Trimurti/Triloka: Kamadhatu/Bhurloka, Rupadhatu/Bhuvarloka, Arupadhatu/Svarloka) dari Balai Pelestarian Kebudayaan (Diakses: 2026-11-15)
- **Date recorded:** 2026-11-15

---

## 4. Tabel Verifikasi Aktual (Verified on Host Machine)

Seluruh pengujian di bawah ini dijalankan secara nyata pada lingkungan pengguna (bukan angka simulasi atau teks salinan):

| Item Pengujian | Status Aktual | Tanggal Uji | Lingkungan / Toolchain | Rincian Hasil Terverifikasi |
|---|---|---|---|---|
| `python ray_generator.py` | **PASS** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | Arah kamera: `(0.800, 0.000, -1.000)`, arah satuan: `(0.625, 0.000, -0.781)`. |
| `python volume_render.py` | **PASS** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | Bobot: `(0.500, 0.250, 0.250)`, jumlah bobot: `1.000`, warna akhir: `(0.500, 0.250, 0.250)`. |
| `python check_provenance.py` | **PASS** | 2026-11-15 | Python 3.13.7 | Seluruh 4 field provenance wajib terdeteksi lengkap pada README.md. |
| `python tests.py` | **ALL CHECKS PASSED (20 ok)** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | 17 uji bawaan + 3 uji ekstensi baru (sigma_init, scene bounds, break-gradient). |
| Finite-Difference Gradcheck | **PASS** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | Galat terburuk `max|err| = 4.89e-11` (jauh di bawah ambang batas $10^{-6}$). |
| Break-it-on-purpose Check | **VERIFIED (HAS TEETH)** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | Skrip `lab2_break_gradient.py` membuktikan galat melonjak ke `1.91e-01` saat suku oklusi dihilangkan. |
| View-Coverage Regression | **PASS (+2.64 dB)** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | Model 2-view: novel PSNR `9.35 dB`; Model 8-view: novel PSNR `11.99 dB` (selisih `+2.64 dB > 1.0 dB`). |
| Pitfall sigma_raw Sweep | **VERIFIED** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | $\sigma_\text{init} = -5.0$ mandek pada PSNR `12.21 dB` vs $\sigma_\text{init} = 0.0$ mencapai `17.56 dB`. |
| Pitfall 3rd View Sweep | **VERIFIED** | 2026-11-15 | Python 3.13.7, NumPy 2.2.2 | Penambahan sudut ke-3 pada $160^\circ$ memulihkan novel view PSNR sebesar `+2.07 dB`. |
| `ar_app/make_temple_glb.py` | **PASS** | 2026-11-15 | Python 3.13.7, pygltflib 1.16.5 | Menghasilkan GLB metrik 9.4 KB dan `hotspots.json` 5 hotspot secara deterministik. |
| `ar_app/verify_ar_app.py` | **ALL CHECKS PASSED (10 ok)** | 2026-11-15 | Playwright 1.65.2, Chromium v1255 | Model WebGL termuat, 5 hotspot terpasang, toggle bahasa memperbarui panel terbuka tanpa klik ulang (D3 fix). |
| Simulasi Clean-Clone | **PASS** | 2026-11-15 | Git, Windows Temp Directory | Replikasi repositori bersih berhasil 100% (20 tests passed, GLB regenerasi identik). |
| Pengujian AR Perangkat Fisik | **MENUNGGU PENGGUNA (G7)** | — | Android Chrome (Scene Viewer) / iOS Safari (Quick Look) | Pengguna membuka URL GitHub Pages pada ponsel fisik dan mengonfirmasi penempatan di lantai/meja. |

---

## 5. Batasan & Deviasi yang Diketahui (Known Deviations)

1. **Penggunaan Capture Sintetis Analitik:** Eksperimen NeRF modul ini menggunakan penangkapan multi-view sintetis 8 sudut pandang ring (`capture.py`) dan grid voxel beresolusi $12^3$ yang dioptimasi pada CPU via NumPy, sebagai representasi terisolasi dari pipeline riil `nerfstudio` / Instant-NGP yang membutuhkan GPU CUDA dan estimasi pose COLMAP.
2. **Nearest-Neighbour Voxel Lookup:** Forward pass menggunakan interpolasi voxel terdekat untuk menjaga penurunan turunan backward pass berbentuk *scatter-add* analitik yang dapat diturunkan dengan tangan dan diuji unit test.
3. **Pengujian Sesi AR Fisik:** Verifikasi otomatis Playwright memvalidasi seluruh fungsionalitas aplikasi hingga sebelum proses handoff OS (WebXR / Scene Viewer / Quick Look). Penempatan model di permukaan fisik nyata diserahkan kepada pengujian manual pengguna pada perangkat ponsel fisik.
