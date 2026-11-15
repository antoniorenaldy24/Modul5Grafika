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
