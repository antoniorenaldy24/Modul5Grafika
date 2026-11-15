# Changelog — Praktikum Modul 5: AI Graphics (Pusaka3D)

Catatan kronologis perubahan file, implementasi, dan pengujian aktual.

---

## [2026-11-15] — Fase 1: Project Audit & Planning

### Ditambahkan (Added)
- Inisialisasi repositori Git dan commit baseline starter: `bd88701` (*"chore: import starter Module5 (unmodified)"*).
- Pembuatan struktur direktori bukti dan laporan:
  - `laporan/`
  - `evidence/baseline/`
  - `evidence/prelim/`
  - `evidence/lab1/`
  - `evidence/lab2/`
  - `evidence/lab3/`
  - `evidence/final/`
- Pembuatan dokumen pelacak keputusan dan perubahan:
  - `decision_log.md` (entri awal DL-001 hingga DL-011)
  - `changelog.md`
  - `viva_notes.md`
- Salinan snapshot capture baseline: `data/pusaka_capture_baseline/`.
- Skrip pengujian inspeksi oklusi empiris: `evidence/baseline/inspect_hotspot.py`.

### Dependensi Terpasang (Dependencies)
- Python 3.13.7 (Windows NT 10.0.26300.0, AMD64)
- NumPy 2.2.2
- pygltflib 1.16.5
- matplotlib 3.10.8
- playwright 1.65.2 + Chromium headless shell v1255

### Pengujian Baseline Aktual (Verified on User Machine)
1. `python ray_generator.py`:
   - unnormalised camera-space direction: `(0.800, -0.000, -1.000)`
   - normalised direction: `(0.625, -0.000, -0.781)`
   - Transkrip tersimpan di `evidence/baseline/ray_generator.txt`.
2. `python volume_render.py`:
   - Sample weights: `(0.500, 0.250, 0.250)`, background weight: `0.000`, sum: `1.000`.
   - Final color: `(0.500, 0.250, 0.250)`.
   - Transkrip tersimpan di `evidence/baseline/volume_render.txt`.
3. `python capture.py`:
   - Sukses merender 8 view ring (`view_000.ppm` s.d. `view_315.ppm`) dan `poses.json`.
   - Transkrip tersimpan di `evidence/baseline/capture.txt`.
4. `python fit_nerf_toy.py`:
   - Train MSE: iter 0 = 0.13714, iter 799 = 0.00912.
   - Mean train PSNR: `20.69 dB`.
   - Novel view (22.5 deg) PSNR: `14.44 dB`.
   - Transkrip tersimpan di `evidence/baseline/fit_nerf_toy.txt`.
   - PPM visual baseline diamankan ke `evidence/baseline/novel_view_*.ppm`.
5. `python nerf_bug.py`:
   - BUGGY (2 views [0, 20] deg): train PSNR `21.03 dB`, novel (190 deg) PSNR `9.30 dB`.
   - FIXED (8 views spread): train PSNR `19.49 dB`, novel (190 deg) PSNR `12.02 dB`.
   - Selisih peningkatan novel view: `+2.71 dB` (memenuhi syarat `> 1.0 dB`).
   - Transkrip tersimpan di `evidence/baseline/nerf_bug.txt`.
   - PPM visual baseline diamankan ke `evidence/baseline/bug_novel_*.ppm`.
6. `python tests.py`:
   - **ALL CHECKS PASSED (17 ok)**.
   - Finite-difference worst error: `max|err| = 4.89e-11`.
   - Novel-view PSNR gap: `2.71 dB`.
   - Transkrip tersimpan di `evidence/baseline/tests.txt`.
7. `ar_app/make_temple_glb.py`:
   - Sukses membangun `pusaka_temple.glb` (9.4 KB) dan `hotspots.json` (5 hotspots).
   - Git diff bersih terhadap file starter (deterministik).
8. `ar_app/verify_ar_app.py`:
   - Server lokal berjalan di port 8743 (`python -m http.server 8743 --directory ar_app`).
   - Sukses verifikasi Playwright headless: **10 checks passed**.
   - Transkrip tersimpan di `evidence/baseline/verify_ar_app.txt`.
9. Investigasi Temuan D3 & D4:
   - D3 dikonfirmasi: `app.js` tidak memperbarui teks panel info aktif saat toggle bahasa diklik jika panel sudah terbuka.
   - D4 dikonfirmasi: `<model-viewer>` v3.5.0 secara internal mereduksi opasitas hotspot terhalang menjadi `opacity: 0.25` daripada menambahkan kelas `.hidden`.

---

## [2026-11-15] — Fase 2: Preliminary Study

### Ditambahkan (Added)
- `laporan/01_preliminary_study.md`:
  - Penyelesaian komprehensif seluruh pertanyaan Q1.(a)–(c), Q2.(a)–(c), Q3.(a)–(c), Q4.(a)–(d), dan Q5 (panjang >5.000 kata, melebihi syarat minimal 4 halaman spasi 1.5).
  - Derivasi manual lengkap E1 dan E2 yang cocok dengan kode.
  - Perumusan hukum Beer-Lambert, partisi konveks transmitansi, dan analisis matematis bencana $\sigma < 0$.
  - Penjelasan metode finite difference sebelum rujukan kode.
  - Riset faktual bertanggal untuk protes ArtStation (Desember 2022) dan scan Nefertiti (2016) dengan URL riil.
  - Diagram ASCII untuk ray generation dan volume compositing, serta registri placeholder P-01, P-02, P-03.
- Commit Git: `748829e` (*"docs(prelim): complete Preliminary Study Q1-Q5 with derivations and incident analysis (Phase 2)"*).

---

## [2026-11-15] — Fase 3: Lab Implementation

### Ditambahkan & Dimodifikasi (Added & Modified)
- **Lab 1:**
  - `check_provenance.py`: Linter otomatis pemeriksaan metadata lisensi pada `README.md`.
  - `lab1_my_pixel_ray.py`: Skrip perhitungan ray kamera ponsel pengguna untuk piksel $(3000, 1000)$ ($f_\text{px} = 2797.900\text{ px}$), menghasilkan arah $(0.3269, 0.1701, -0.9296)$ presisi $\ge 3$ desimal.
- **Lab 2:**
  - `nerf_toy.py`:
    - Menambahkan bentuk adegan asli: Altar Perwara Pendamping ($x, z \in [0.58, 0.82], y \in [-0.60, -0.15]$, warna terracotta `(0.85, 0.40, 0.22)`) dalam batas $[-1, 1]^3$.
    - Menambahkan parameter `sigma_init: float = 0.0` pada `VoxelGrid` (mempertahankan default 0.0).
  - `lab2_break_gradient.py`: Pengujian gradien *break-it-on-purpose* yang membuktikan galat melonjak ke $0.191$ saat suku akumulasi sufiks dihilangkan.
  - `lab2_sigma_init_sweep.py`: Sapuan inisialisasi $\sigma_\text{raw} \in \{-5.0, -2.0, 0.0, 2.0\}$ untuk memvalidasi pitfall crushed-gradient secara numerik.
  - `lab2_third_view.py`: Sapuan penambahan sudut pandang ke-3 untuk memulihkan novel view PSNR.
  - `tests.py`: Memperluas pengujian dari 17 menjadi **20 pemeriksaan unit test**:
    - `test_voxel_grid_sigma_init_extension()`
    - `test_own_scene_shape_bounds()`
    - `test_break_gradient_catches_bug()`
- **Lab 3:**
  - `ar_app/app.js`: Memperbaiki bug D3 sehingga tombol toggle bahasa secara dinamis memperbarui teks panel info yang sedang terbuka tanpa perlu mengetuk ulang hotspot.
  - `ar_app/style.css`: Menambahkan transisi opasitas halus pada oklusi hotspot.
  - `ar_app/verify_ar_app.py`: Memperbarui pengujian untuk memvalidasi perbaikan D3 dan mengalihkan penyimpanan bukti ke `evidence/lab3/` tanpa merusak tangkapan layar bawaan.
  - `.github/workflows/pages.yml`: Alur kerja GitHub Actions untuk publikasi otomatis `ar_app/` ke GitHub Pages via HTTPS.
  - `reproduce_from_clean.md`: Panduan replikasi mandiri langkah demi langkah.
- Commit Git: `aca61ee` (*"feat(lab1-3): implement phone ray, scene extension, gradient break-it, pitfall sweeps, occlusion testing, and D3 fix"*).

---

## [2026-11-15] — Fase 4: Experiment & Validation

### Hasil Pengujian Aktual Pasca-Modifikasi
1. **Regenerasi Capture Adegan Baru (`capture.py`):**
   - Sukses merender 8 view adegan yang memuat candi dan altar perwara.
   - Bukti tersimpan di `evidence/lab2/capture.txt` dan `data/pusaka_capture/`.
2. **Pelatihan NeRF Toy pada Adegan Baru (`fit_nerf_toy.py`):**
   - MSE turun dari $0.13652$ ke $0.00989$ (800 iterasi).
   - Rata-rata PSNR sudut latih: **$20.21\text{ dB}$**.
   - Held-out novel view ($22.5^\circ$) PSNR: **$14.61\text{ dB}$**.
   - Bukti tersimpan di `evidence/lab2/fit_nerf_toy.txt` dan `evidence/lab2/novel_view_*.ppm`.
3. **Pemeriksaan Diagnose-and-Fix (`nerf_bug.py`):**
   - BUGGY (2 views $[0^\circ, 20^\circ]$): novel view ($190^\circ$) PSNR $= 9.35\text{ dB}$.
   - FIXED (8 views spread): novel view ($190^\circ$) PSNR $= 11.99\text{ dB}$.
   - Selisih peningkatan novel view: **$+2.64\text{ dB}$** (memenuhi syarat $> 1.0\text{ dB}$).
   - Bukti tersimpan di `evidence/lab2/nerf_bug_output.txt` dan `evidence/lab2/bug_novel_*.ppm`.
4. **Sapuan Pitfall $\sigma_\text{raw}$ (`lab2_sigma_init_sweep.py`):**
   - $\sigma_\text{init} = -5.0 \implies$ MSE akhir $0.06012$, PSNR $12.21\text{ dB}$ (terhambat $\text{sigmoid}(-5) \approx 0.0067$).
   - $\sigma_\text{init} = 0.0 \implies$ MSE akhir $0.01755$, PSNR $17.56\text{ dB}$ (konvergensi optimal).
   - Bukti tersimpan di `evidence/lab2/sigma_init_sweep.csv`.
5. **Sapuan View Ke-3 (`lab2_third_view.py`):**
   - Sudut $160^\circ$ memulihkan novel view PSNR hingga $11.42\text{ dB}$ (keuntungan $+2.07\text{ dB}$ di atas baseline 2-view).
   - Bukti tersimpan di `evidence/lab2/third_view_sweep.csv`.
6. **Prediksi dan Pengujian Oklusi Hotspot:**
   - Komitmen prediksi tertulis di `laporan/prediksi_oklusi.md` di-commit sebelum pengujian: `5276d70`.
   - Uji Playwright `lab3_occlusion_test.py` membuktikan relief panel ter-occlude pada sudut belakang ($180^\circ$, $215^\circ$) dan samping berlawanan ($270^\circ$) dengan reduksi opasitas ke $0.25$, sedangkan stupa di puncak tetap terlihat $1.0$ dari seluruh sudut.
   - Bukti tersimpan di `evidence/lab3/occlusion_test.txt`.
7. **Simulasi Clean-Clone:**
   - Kloning ke direktori sementara membuktikan seluruh 20 test suite lulus dan model GLB teregenerasi secara identik.
   - Bukti tersimpan di `evidence/lab3/clean_clone_transcript.txt`.

---

## [2026-11-15] — Fase 5 & 6: Analysis Assignment & Documentation

### Ditambahkan & Diperbarui (Added & Updated)
- `laporan/02_laporan_analisis.md`:
  - Laporan analisis terstruktur resmi (>6.900 kata) mencakup Bab 0 s.d. 7, Matriks Penelusuran Tugas, dan Registri Placeholder Gambar L1-01 s.d. L3-11.
  - Seluruh data numerik merujuk langsung pada bukti transkrip nyata.
  - Memuat 4 batasan konkret (*limitations*) dan satu paragraf integrasi capstone Modul 3/4.
- `README.md`:
  - Diperbarui secara menyeluruh: membersihkan rujukan usang, menyertakan tabel perintah lengkap, menambahkan blok resmi `Provenance & License` yang lulus linter `check_provenance.py`, dan menyajikan tabel verifikasi host pengguna aktual.
- `decision_log.md`:
  - Dilengkapi entri keputusan desain DL-001 s.d. DL-011.

---

## [2026-11-15] — Fase 7: Unified Q&A Practicum Report

### Ditambahkan & Diperbarui (Added & Updated)
- `laporan/laporan_praktikum_modul5.md`:
  - Penggabungan utuh seluruh komponen laporan praktikum ke dalam format terpadu Tanya-Jawab (Q&A):
    - **Bagian I:** Tugas Pendahuluan (Q1–Q5) secara mendalam, lengkap dengan perumusan KaTeX, diagram ASCII ray & volume compositing, dan tinjauan etika bertanggal.
    - **Bagian II:** Pelaksanaan Praktikum (Lab 1, Lab 2, Lab 3) yang disajikan secara ringkas, padat, dan berbasis angka faktual host pengguna.
    - **Bagian III:** Tugas Analisis (A1–A5) yang menjawab seluruh kewajiban rubrik secara tajam dan terukur.
    - **Lampiran A & B:** Matriks Penelusuran Tugas (Traceability Matrix) dan Registri 27 Placeholder Gambar Terstandarisasi.
- `decision_log.md`:
  - Menambahkan entri DL-012 mencatat rasionalisasi format laporan tunggal terpadu tanya-jawab.

---

## [2026-11-15] — Fase 8: Automated Report Figure Generation

### Ditambahkan (Added)
- `generate_report_figures.py`:
  - Skrip otomasi cerdas pembangkit 21 gambar teknis berbasis data dan transkrip nyata:
    - **Diagram Vektor Teknis:** `prelim_ray_diagram.png` (P-01), `prelim_compositing_diagram.png` (P-02), `prelim_gradcheck_flow.png` (P-03).
    - **Komposit Visual Adegan Asli & NeRF:** `lab2_own_shape_views.png` (L2-04), `lab2_fit_novel_comparison.png` (L2-05), `lab2_bug_novel_comparison.png` (L2-07), `lab2_sigma_init_mse_curves.png` (L2-08).
    - **Tangkapan Layar Web AR (Playwright Headless Chromium):** `lab3_ar_overview.png` (L3-01), `lab3_infopanel_en.png` (L3-02), `lab3_infopanel_id.png` (L3-03), `lab3_quizmode.png` (L3-04), `lab3_occlusion_pair.png` (L3-05).
    - **Tangkapan Layar Terminal PowerShell Riil:** L1-02, L1-04, L2-01, L2-02, L2-03, L2-06, L2-09, L3-09, L3-11.
- `decision_log.md`:
  - Menambahkan entri DL-013 yang mendefinisikan batasan otomasi skrip vs foto fisik mandiri pengguna demi integritas akademik viva.
