# agent.md — Instruksi Utama (SSOT) Praktikum Modul 5: AI Graphics — NeRF, World Models & Augmented Reality

> **Mata kuliah:** Grafika Komputer (Undergraduate Computer Graphics Practicum), S1 Informatika, Fakultas Teknik, Universitas Muhammadiyah Surabaya.
> **Proyek:** *Pusaka3D* — Modul 5 (capstone dry run; mengintegrasikan Modul 1–4).
> **Sumber yang diaudit:** `Module5_English.pdf` (28 halaman, versi "Last updated: September 16, 2026") dan `Module5_Code.zip` (22 file, folder akar `Module5/`).
> **Bahasa dokumen ini:** Indonesia. Istilah teknis, nama fungsi/variabel/file, dan notasi matematis dipertahankan seperti sumber.

File ini adalah **Single Source of Truth** bagi AI coding agent. Agent **tidak perlu membuka ulang PDF** untuk mengetahui apa yang harus dikerjakan. Jika ada konflik antara file ini dan PDF, **PDF menang** — catat konfliknya di `decision_log.md`.

---

## 0. Cara Membaca File Ini

### 0.1 Legenda tag sumber

| Tag | Arti |
|---|---|
| `[PDF h.N]` | Informasi berasal dari halaman N `Module5_English.pdf` (nomor halaman = nomor halaman PDF, bukan nomor cetak). |
| `[ZIP]` | Fakta diverifikasi dengan membaca file di `Module5_Code.zip`. |
| `[DIJALANKAN]` | Fakta diperoleh dengan benar-benar menjalankan kode saat audit (Python 3.12.3, NumPy 2.5.4, Linux). |
| `[LUAR-PDF]` | Pengetahuan teknis di luar PDF. **Bukan** berasal dari modul. Wajib diverifikasi ke sumber primer sebelum dikutip di laporan. |
| `[ANALISIS]` | Turunan/analisis penyusun file ini (mis. derivasi matematis) — benar menurut penyusun, tetapi bukan klaim dari PDF. |
| `[TIDAK-TERSEDIA]` | Informasi tidak ada di PDF/ZIP dan tidak dapat diverifikasi. **Jangan dikarang; tanyakan ke pengguna.** |
| `[KEPUTUSAN]` | Keputusan desain penyusun karena PDF tidak eksplisit. Catat di `decision_log.md`. |

### 0.2 Legenda pembagian peran

| Tag | Arti |
|---|---|
| **[AGENT]** | Agent mengerjakan sendiri sampai selesai. |
| **[PENGGUNA]** | Hanya pengguna yang dapat/boleh mengerjakan (butuh foto sendiri, perangkat fisik, akun, screenshot, atau pernyataan pribadi). Agent **berhenti dan meminta**, tidak mengarang. |
| **[AGENT→PENGGUNA]** | Agent menyiapkan draf/skrip; pengguna meninjau/menjalankan/menyetujui sebelum dianggap final. Draf diberi penanda `⚠ KONFIRMASI PENGGUNA`. |

---

## 1. Misi dan Aturan Emas

### 1.1 Misi

Menyelesaikan seluruh Praktikum Modul 5 secara jujur dan dapat ditelusuri: **Preliminary Study → Lab 1 → Lab 2 → Lab 3 → Analysis Assignment**, memakai `Module5_Code.zip` sebagai fondasi (*reuse before rebuild*), dan menghasilkan:

1. Kode terverifikasi (starter + perluasan asli),
2. Laporan Markdown (Preliminary Study dan Laporan Analisis) siap diekspor ke Word,
3. Dokumentasi pengembangan (`README.md`, `decision_log.md`, `changelog.md`),
4. Folder bukti dengan **placeholder gambar** (gambar aktual diambil pengguna secara manual),
5. Aplikasi AR (`ar_app/`) yang siap dipublikasikan ke HTTPS (GitHub Pages).

### 1.2 Aturan emas (tidak boleh dilanggar)

1. **Jangan mengarang** hasil eksperimen, angka PSNR/MSE, keluaran terminal, hasil uji perangkat, screenshot, sumber/kutipan, atau tanggal. Semua angka di laporan harus berasal dari eksekusi nyata pada mesin pengguna (simpan transkripnya di `evidence/`).
2. **Jangan membuat/menyisipkan gambar aktual** (PNG/JPG/SVG hasil render, plot, screenshot, diagram raster) ke laporan. Siapkan **placeholder** sesuai Bagian 12. Diagram teks (ASCII) di blok kode **boleh**.
3. **Jangan menimpa starter secara destruktif.** Pertahankan perilaku bawaan; tambahkan parameter dengan default yang sama dengan perilaku lama.
4. **Jangan menganggap selesai hanya karena program berjalan/ter-compile.** Selesai = semua butir PDF pada checklist Bagian 13 terpenuhi + bukti.
5. **Jangan mengklaim sesuatu sudah dijalankan jika belum.** Jika environment tidak mendukung (mis. tidak ada akses ke `cdn.jsdelivr.net`, tidak ada perangkat fisik, tidak ada GPU), tulis keterbatasannya dan beri langkah manual untuk pengguna.
6. **Jangan melewatkan satu pun soal/subsoal** (Bagian 8). Setiap soal harus terjawab dan tercantum di *traceability matrix* (Bagian 13).
7. **Dokumentasi diperbarui selama pengerjaan**, bukan di akhir dari ingatan: setiap perubahan kode → entri `changelog.md`; setiap pilihan teknis → entri `decision_log.md`; commit Git kecil dan bermakna.
8. **Semua pernyataan faktual eksternal** (insiden ArtStation, Nefertiti, dokumentasi nerfstudio/model-viewer/WebXR) harus bersumber dari halaman yang benar-benar dibaca (web search/fetch), lengkap dengan tanggal dan URL. Jika agent tidak punya akses web → tandai `[TIDAK-TERSEDIA]` dan minta pengguna mengisi.

### 1.3 Catatan integritas akademik (penting untuk penilaian)

PDF menyatakan `[PDF h.28]`: *"Submissions indistinguishable from an unmodified starter repo, or from a direct LLM completion of this brief, score zero on the 'pemahaman & pipeline' and 'aplikasi AR / integrasi' rows regardless of whether they run."* Selain itu ada sidang lisan (viva) `[PDF h.27–28]`. Konsekuensi operasional untuk agent:

- Setiap perubahan **harus punya alasan** yang terkait butir PDF dan tercatat di `decision_log.md` (bukan sekadar ganti nama variabel/format).
- Item **[PENGGUNA]** (foto sendiri, uji perangkat fisik, prediksi pribadi, screenshot, publikasi URL) **tidak boleh diisi agent** seolah-olah itu milik pengguna.
- Agent wajib menyiapkan `viva_notes.md` (Bagian 9, Fase 7) agar pengguna **benar-benar memahami** kode/commit yang akan di-*walk-through*. Laporan berbasis pemahaman pengguna, bukan salinan.
- Agent boleh mengusulkan *draf* teks refleksi/jawaban, tetapi bagian yang menyatakan pengalaman/keputusan pribadi diberi `⚠ KONFIRMASI PENGGUNA` agar pengguna menulis ulang dengan kata-katanya sendiri.

---

## 2. Pembagian Peran: Agent vs Pengguna (Gerbang Wajib)

Agent **berhenti dan bertanya** di gerbang berikut (kerjakan bagian lain yang tidak terblokir terlebih dahulu):

| # | Gerbang | Butir PDF | Peran | Yang diminta agent ke pengguna |
|---|---|---|---|---|
| G1 | Toolchain nyata (OS, Python, browser, tanggal) | Lab 1.1 | PENGGUNA melaporkan / AGENT menjalankan perintah versi | Nama OS & versi, browser yang dipakai menguji AR app. Agent mengambil versi Python/NumPy via perintah. |
| G2 | Foto capture sendiri 15–30 foto, atau deklarasi fallback | Lab 1.2 | PENGGUNA | "Apakah Anda memiliki 15–30 foto sebuah objek kecil/sudut bangunan? Jika tidak, konfirmasi memakai fallback `capture.py` (8 view sintetis)." |
| G3 | Data kamera ponsel (model, focal length EXIF/spek sensor, lebar gambar px), piksel yang dipilih | Lab 1.4, A1 | PENGGUNA memberi data / AGENT menghitung & memverifikasi | Model ponsel, `FocalLength` (mm) + lebar sensor (mm) **atau** `FocalLengthIn35mmFilm`, lebar gambar (px). |
| G4 | Jawaban "sebelum melihat angka" (Lab 2.3) dan prediksi oklusi (Lab 3.2) | Lab 2.3, Lab 3.2 | AGENT→PENGGUNA | Tulis prediksi **sebelum** menjalankan pengujian; pengguna menyetujui/menyunting. Catat waktu/commit prediksi (Bagian 8D). |
| G5 | Pilihan Lab 3.1: (a) model sendiri atau (b) pertahankan candi + 5 hotspot tema baru | Lab 3.1 | PENGGUNA memilih | Pilihan (a)/(b), tema, dan sumber/lisensi aset jika (a). |
| G6 | Publikasi HTTPS (GitHub Pages) dan URL hasil | Lab 3.3, A5 | PENGGUNA | Agent menyiapkan workflow/instruksi; pengguna melakukan push, mengaktifkan Pages, dan memberi URL. |
| G7 | Uji AR di perangkat fisik (Android Chrome → Scene Viewer / iPhone Safari → Quick Look) | Lab 3.4, A4 | PENGGUNA | Perangkat, versi OS, browser, dan apa yang terlihat (model menempel di permukaan? skala wajar?). |
| G8 | Semua screenshot/gambar | Bagian 12 | PENGGUNA | Mengambil gambar sesuai spesifikasi placeholder. |
| G9 | Tenggat pengumpulan | Rubrik "Ketepatan waktu 10%" | PENGGUNA | `[TIDAK-TERSEDIA]` di PDF. Tanyakan tanggal tenggat Preliminary Study (sebelum lab) dan laporan akhir. |
| G10 | Klarifikasi format penyerahan (satu/dua dokumen, format Word/PDF, lisensi aset starter) | Bagian 11 | PENGGUNA | Lihat `[KEPUTUSAN]` pada Bagian 11.1. |

---

## 3. Ringkasan Modul 5 (dari PDF)

### 3.1 Inti materi `[PDF h.1–8]`

Modul 3 memproyeksikan titik 3D ke piksel 2D. Modul 5 **membalik proyeksi itu**: dari piksel → sinar (ray) → ambil banyak sampel sepanjang sinar → komposit warna dan densitas (volume rendering, dasar NeRF) alih-alih hanya permukaan terdekat (z-buffer). Lalu renderer dibuat **diferensiabel** (dihitung gradiennya dengan tangan), diverifikasi dengan *finite differences*, dan dipakai merekonstruksi adegan 3D dari beberapa gambar 2D lewat *gradient descent*. Terakhir, kirimkan produk nyata: **Pusaka3D AR Explainer** (`<model-viewer>`, hotspot tap-to-learn, mode kuis, bilingual EN/ID).

Pemetaan CPMK: Sub-CPMK-6 ("Mampu menerapkan grafika modern berbasis AI: NeRF, AI-generated world model, & Augmented Reality"), langkah integrasi juga melayani Sub-CPMK-7 `[PDF h.1]`.

Alur volume rendering yang harus dihafal `[PDF h.5]`:

```
Pixel (u,v) --invert--> Ray o + t·d --march--> Samples along the ray (σ_i, c_i) --σ,c→α--> Composite (front→back) --Σ w_i c_i--> Pixel colour
```

### 3.2 Learning Outcomes `[PDF h.8]`

- **LO1.** Membalik proyeksi pinhole: dari piksel + intrinsik kamera → ray 3D (ruang kamera dan dunia).
- **LO2.** Mengubah densitas+panjang langkah menjadi opasitas (α = 1 − e^(−σδ)) dan mengomposit sampel front-to-back sambil melacak transmittance.
- **LO3.** Menjelaskan secara konseptual bagaimana NeRF merepresentasikan adegan dan mengapa renderer diferensiabel mengubah "render adegan" menjadi "belajar adegan dari foto".
- **LO4.** Menurunkan gradien rumus compositing dengan tangan dan memverifikasinya terhadap finite differences.
- **LO5.** Melatih volume renderer diferensiabel kecil dengan gradient descent untuk merekonstruksi adegan 3D dari beberapa view 2D, dan mengevaluasinya pada **viewpoint held-out**.
- **LO6.** Mendiagnosis rekonstruksi yang gagal generalisasi karena view terlalu sedikit/terlalu mirip (dari bukti training-view vs novel-view) dan memperbaikinya dengan memperbaiki *view coverage*.
- **LO7.** Mencatat lisensi dan provenance aset 3D gratis/AI-generated dan menjelaskan pentingnya dengan insiden nyata bertanggal.
- **LO8.** Membangun dan mengirim aplikasi AR web (`<model-viewer>`) yang menempatkan model 3D di dunia nyata dengan skala wajar plus konten edukatif interaktif (hotspot).

### 3.3 Rubrik penilaian `[PDF h.28]`

"Rubrik Praktikum Modul 5 — Grafika AI: NeRF/World Model/AR". Tiap kriteria diberi skor **1–4**; **Nilai = Σ (bobot% × skor/4)**, skala 0–100.

| Kriteria | Bobot | Bukti yang harus ada (pemetaan penyusun `[KEPUTUSAN]`) |
|---|---:|---|
| Pemahaman & pipeline (NeRF/world model) | 25% | Preliminary Study (Q1–Q3), derivasi gradien, finite-difference check + *break-it-on-purpose*, jawaban viva, penjelasan perubahan kode yang asli |
| Kualitas hasil rekonstruksi/pembangkitan | 25% | Angka train/novel PSNR nyata, scene tambahan sendiri, diagnose-and-fix (+>1 dB), perbaikan berbasis pitfall terukur |
| Aplikasi AR / integrasi | 25% | AR app jalan di HTTPS, hotspot sendiri, keputusan oklusi + prediksi, uji perangkat fisik, paragraf integrasi M3/M4, limitations |
| Pemanfaatan aset & interpretasi | 15% | Provenance/lisensi aset, refleksi insiden (ArtStation & Nefertiti), sumber & tanggal |
| Ketepatan waktu | 10% | Tenggat `[TIDAK-TERSEDIA]` → tanyakan pengguna (G9) |

Assessment criteria khusus Preliminary Study `[PDF h.10]`: **ketepatan hitungan manual ray (Q1b) dan compositing (Q2c); penalaran differentiability/activation (Q3b); praktik provenance yang diusulkan (Q4c).**

### 3.4 Deliverable yang diminta PDF

1. **Preliminary Study** — kirim *sebelum lab*; minimal 4 halaman, spasi 1.5, kata-kata sendiri, diagram, contoh hitung kecil; kutip Mildenhall et al. (ECCV 2020), Marschner & Shirley 5e Bab 4 (Ray Tracing) dan Bab 13 (kamera), dokumentasi `<model-viewer>` dan WebXR `[PDF h.9]`.
2. **Hasil Lab 1–3** (kode + bukti + refleksi) `[PDF h.24–25]`.
3. **Laporan Analisis terstruktur** (A1–A5) + siap menjalankan `python tests.py` dan membahas satu commit dalam viva `[PDF h.27–28]`.
4. **URL AR app yang di-hosting** (HTTPS) `[PDF h.25, 27]`.
---

## 4. Hasil Audit Starter Project (`Module5_Code.zip`)

### 4.1 Struktur nyata hasil ekstraksi `[ZIP]`

Akar proyek = folder yang berisi `nerf_toy.py` (di ZIP bernama `Module5/`). Sebut sebagai `PROJECT_ROOT`. Jika `agent.md` diletakkan satu tingkat di atasnya, `cd Module5` dahulu.

```
Module5/
├── .gitignore                 (__pycache__/, *.pyc, out/)   ← folder out/ TIDAK ikut commit
├── README.md                  (11 KB; toolchain, unit table, "Verified", "Known deviations")
├── requirements.txt           (numpy>=1.24, pygltflib>=1.16, matplotlib>=3.7; playwright opsional)
├── ray_generator.py           pixel→ray; generate_rays(); running_example() = E1
├── volume_render.py           alpha_from_density; composite(); render_ray(); running_example() = E2
├── nerf_toy.py                scene analitik, kamera look-at, VoxelGrid, render_grid, backward_grid, train
├── capture.py                 capture sintetis 8 view ring → data/pusaka_capture/
├── fit_nerf_toy.py            melatih grid 12³ pada 8 view; lapor PSNR train & novel; tulis out/*.ppm
├── nerf_bug.py                diagnose-and-fix: 2 view berdekatan vs 8 view tersebar; novel view 190°
├── tests.py                   17 pemeriksaan (E1, E2, finite-difference, view-coverage)
├── data/pusaka_capture/
│   └── poses.json             HANYA ini yang ada di ZIP (8 PPM TIDAK disertakan; dibuat oleh capture.py)
└── ar_app/
    ├── index.html             <model-viewer> (CDN jsdelivr, versi 3.5.0) + panel info + kuis + footer
    ├── app.js                 fetch hotspots.json, suntik hotspot, panel, toggle bahasa, mode kuis
    ├── style.css
    ├── make_temple_glb.py     membangun pusaka_temple.glb + hotspots.json (deterministik)
    ├── verify_ar_app.py       Playwright/Chromium headless, 10 pemeriksaan, tulis 1 screenshot
    ├── assets/pusaka_temple.glb   (9.604 byte), assets/hotspots.json
    └── screenshots/           4 PNG (390×800) milik penulis modul — BUKAN bukti milik pengguna
```

Tidak ada: `.git/`, `LICENSE`, `pytest`, `package.json`, folder `evidence/`, `laporan/`, file `Module5_EN.tex`, atau `../../figures/make_figures_m5.py` (disebut di README tetapi tidak ada di ZIP).

### 4.2 Tanggung jawab tiap file dan parameter kunci `[ZIP]`

| File | Fungsi inti & detail yang harus diketahui |
|---|---|
| `ray_generator.py` | `pixel_to_camera_dir(u,v,fx,fy,cx,cy)` → `(x, -y, -1)` dengan `x=(u-cx)/fx`, `y=-(v-cy)/fy` (belum dinormalisasi; **tanpa** offset 0.5 piksel). `camera_to_world_ray()` memutar arah dengan `cam_to_world @ d` dan memasangkannya dengan posisi kamera. `generate_rays()` batched, memakai **pusat piksel (+0.5)** dan mengembalikan arah ternormalisasi. `running_example()`: f=100, pp=(320,240), piksel (400,240). |
| `volume_render.py` | `alpha_from_density(σ,δ)=1−exp(−σδ)`; `composite(alphas,colors)` → `(final_color, weights, transmittance, background_weight)`; `render_ray()` mendukung `is_opaque` (α=1 langsung). `running_example()` = E2 (σ=1, δ=ln2 ⇒ α=0.5; sampel 3 opaque). |
| `nerf_toy.py` | **Ground truth**: 4 tier kotak (`_TIERS`) di dalam kubus [−1,1]³, `SCENE_SIGMA=15.0`; `scene_density_color(points)` analitik. **Kamera**: `look_at_c2w`, `ring_camera(angle_deg, radius=3.0, height=1.0)` menatap `(0,−0.1,0)`. **Ray**: `generate_rays(width,height,fov_deg,cam_pos,c2w)` dengan `f = 0.5·W / tan(fov/2)` (FOV horizontal), `cx=W/2`. **Sampling**: `sample_points` — kedalaman tetap `linspace(near,far,n)`, `delta = t[1]−t[0]` (default near=1, far=5, N=32 ⇒ δ=4/31≈0.129). **Render**: `render_analytic`, `_composite_image`, `psnr()` (PSNR=10·log10(1/MSE), dibatasi 99 dB bila MSE≤1e−12). **Grid**: `VoxelGrid(resolution, extent=1.0, seed)` — `sigma_raw` init **nol** (hard-coded), `color_raw ~ N(0, 0.01)`; lookup **nearest-voxel** (bukan trilinear); `forward`, `accumulate` (`np.add.at`), `step(lr)` (gradient descent polos, tanpa momentum). **Backward**: `backward_grid(grid, cache, d_image)` (rumus Bagian 7.3). **Train**: `train(grid, views, W,H,FOV, targets, near, far, n_samples, lr, n_iters, log_every)` — full-batch semua view tiap iterasi; `d_image = 2·diff/n_pix` dengan `n_pix = W·H·n_views`; `history` hanya mencatat iterasi 0, kelipatan `log_every`, dan iterasi terakhir. |
| `capture.py` | `WIDTH,HEIGHT,FOV_DEG = 20,16,50.0`; `NEAR,FAR,N_SAMPLES = 1.0,5.0,32`; `RING_ANGLES=[0,45,…,315]`; `RADIUS=3.0`, `HEIGHT_CAM=1.0`. Menulis `view_XXX.ppm` (P6) + `poses.json` (posisi + matriks c2w). |
| `fit_nerf_toy.py` | `RESOLUTION=12`, `LR=100.0`, `N_ITERS=800`, `NOVEL_ANGLE_DEG=22.5`. **Penting:** `load_capture()` hanya membaca `poses.json`, lalu **me-render ulang target secara analitik**; file PPM **tidak dibaca**. Menulis `out/novel_view_{target,predicted,diff_x4}.ppm`. |
| `nerf_bug.py` | `W,H,FOV=20,16,50`; `LR=100`, `N_ITERS=500`; `NOVEL_ANGLE_DEG=190.0`; `BUGGY_ANGLES=[0,20]`; `FIXED_ANGLES=[0,45,…,315]`; `diagnose_and_fix()` mengembalikan dict (history, PSNR train/novel, citra). Skrip menjalankan `assert gap > 1.0`. Menulis `out/bug_novel_{target,buggy,fixed}.ppm`. |
| `tests.py` | `check`, `check_vec` (counter global); `test_ray_generator` (7), `test_volume_render` (8), `test_backward_matches_finite_difference` (1; grid 4³, citra 4×3, 8 sampel/ray, ε=1e−4, 6 voxel acak σ + 6×3 kanal warna, ambang `max_err < 1e-6`), `test_view_coverage_diagnose_and_fix` (1; `gap > 1.0`). Total **17**. |
| `ar_app/make_temple_glb.py` | `PARTS`: base, body, upper, roof (kotak), relief (kotak tipis di +z), stupa (piramida 4 sisi). `HOTSPOTS`: 5 entri (`base, body, relief, roof, stupa`) bilingual (`name_en/name_id/text_en/text_id`) dengan `position`/`normal` — **tidak ada hotspot untuk `upper`**. Satuan **meter**. Deterministik (hash GLB identik setelah regenerasi `[DIJALANKAN]`). |
| `ar_app/index.html` | `<model-viewer id="viewer" src="assets/pusaka_temple.glb" ar ar-modes="webxr scene-viewer quick-look" ar-scale="fixed" ar-placement="floor" camera-controls touch-action="pan-y" shadow-intensity="1" exposure="1.0" environment-image="neutral" camera-orbit="35deg 75deg 1.2m" min-camera-orbit="auto 20deg auto" max-camera-orbit="auto 100deg auto" field-of-view="30deg">`; tombol AR slot `ar-button`; `#info-panel`, `#quiz-banner`; footer menyebut aset "CC0-equivalent: authored for this course". Skrip `model-viewer` dimuat dari `https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js`. |
| `ar_app/app.js` | IIFE vanilla JS. `fetch("assets/hotspots.json")` → membuat `<button slot="hotspot-<id>" class="hotspot" data-position data-normal>` per hotspot. State: `lang` (`en`/`id`), `quizMode`, `quizTarget`, `quizScore`. `showInfo()`, `handleHotspotClick()`, `pickNewQuizTarget()` (acak). |
| `ar_app/verify_ar_app.py` | Playwright; butuh server di `http://localhost:8743`; menjalankan 10 pemeriksaan; **hanya** menulis `screenshots/m5_ar_overview.png`. |

### 4.3 Baseline yang benar-benar dijalankan saat audit `[DIJALANKAN]`

Lingkungan audit: Linux, Python 3.12.3, NumPy 2.5.4, pygltflib terpasang via pip. Semua skrip dijalankan di salinan proyek. **Agent wajib mengulang baseline di mesin pengguna** (Fase 1) dan memakai angka *milik pengguna* di laporan; angka di bawah hanya pembanding.

| Perintah | Hasil audit |
|---|---|
| `python ray_generator.py` | `(0.800, -0.000, -1.000)` dan `(0.625, -0.000, -0.781)` |
| `python volume_render.py` | bobot `0.500/0.250/0.250`, background `0.000`, jumlah `1.000`, warna `(0.500, 0.250, 0.250)` |
| `python capture.py` | menulis 8 view (`view_000…view_315.ppm` + `poses.json`) |
| `python fit_nerf_toy.py` (~16 dtk) | MSE iter 0/200/400/600/799 = 0.13714 / 0.02095 / 0.01390 / 0.01083 / 0.00912; mean train PSNR **20.69 dB**; novel (22.5°) **14.44 dB** |
| `python nerf_bug.py` (~13 dtk) | BUGGY (2 view [0,20]) train 21.03 dB, novel(190°) **9.30 dB**; FIXED (8 view) train 19.49 dB, novel **12.02 dB**; selisih **+2.71 dB** |
| `python tests.py` (~14 dtk) | **ALL CHECKS PASSED (17 ok)**; `max|err|` finite-difference = **4.66e−11** |
| `python ar_app/make_temple_glb.py` | GLB identik byte-per-byte dengan ZIP; `hotspots.json` identik secara semantik (beda hanya akhir baris CRLF vs LF) |
| bounding box GLB | x,z ∈ [−0.12, 0.12] m; y ∈ [0, 0.42] m ⇒ **tinggi 0.42 m** |
| `python ar_app/verify_ar_app.py` | **GAGAL di sandbox audit** pada "model reported loaded" karena `cdn.jsdelivr.net` tidak dapat dijangkau (model-viewer tidak termuat). Ini keterbatasan jaringan sandbox, **bukan** bukti bug aplikasi; wajib diuji ulang di mesin pengguna yang punya internet. |

Angka yang berbeda tipis dari PDF/README (mis. `max|err|` 4.66e−11 vs "~3e−11") adalah wajar (versi NumPy/CPU berbeda). **Laporkan angka mesin pengguna.**

### 4.4 Status implementasi: sudah ada vs belum ada

**Sudah selesai & berfungsi (digunakan ulang):** ray generator; compositing; scene analitik; VoxelGrid + backward analitik + train; capture ring; pelatihan & evaluasi PSNR; diagnose-and-fix 2 vs 8 view; test E1/E2/gradient/coverage; generator GLB+hotspot; AR app (model, hotspot, panel, bahasa, kuis); skrip verifikasi headless.

**Belum ada / harus dikerjakan:** semua jawaban tulis (Preliminary Study Q1–Q5, refleksi Lab, Analysis A1–A5); capture & perhitungan fokal ponsel; bentuk scene asli tambahan; *break-it-on-purpose*; eksperimen `sigma_raw` init; (opsional-pilihan) eksperimen view ke-3; konten hotspot/model sendiri; provenance/lisensi di README; prediksi oklusi + pengujian; deploy HTTPS; uji perangkat fisik; paragraf integrasi M3/M4; limitations; transkrip clean-clone; seluruh folder `evidence/` dan `laporan/`; `decision_log.md`, `changelog.md`, `viva_notes.md`; pembaruan `README.md`.

---

## 5. Temuan Audit dan Ketidaksesuaian PDF ↔ Starter (dengan Strategi)

Agent wajib mencatat tiap temuan di `decision_log.md` beserta keputusannya.

| ID | Temuan | Bukti | Strategi |
|---|---|---|---|
| **D1** | PDF `[PDF h.17]` menyebut `data/pusaka_capture/` berisi "8 PPMs + poses.json"; ZIP hanya berisi `poses.json`. Lebih jauh, `fit_nerf_toy.py` & `nerf_bug.py` **tidak membaca PPM** (target di-render ulang analitik). | `[ZIP]` | Jalankan `python capture.py` untuk menghasilkan PPM sebagai artefak bukti. Di laporan jelaskan bahwa PPM adalah artefak/bukti visual; pelatihan memakai target hasil render analitik yang identik. Jika ingin pelatihan benar-benar memakai PPM, itu perubahan tambahan (opsional; catat di decision_log). |
| **D2** | `README`/PDF menyebut 4 screenshot PNG; `verify_ar_app.py` hanya menulis `m5_ar_overview.png` (3 lainnya tidak punya generator di ZIP). Semua PNG itu milik penulis modul. | `[ZIP]` | Jangan memakai PNG bawaan sebagai bukti pengguna. Pengguna mengambil screenshot sendiri (Bagian 12). Jika `verify_ar_app.py` dijalankan ulang, ia menimpa `m5_ar_overview.png` — hindari menimpa; arahkan keluaran ke `evidence/lab3/` bila mengubah skrip. |
| **D3** | PDF `[PDF h.20]` menyatakan toggle bahasa "swaps every open and future panel". Di `app.js`, handler `langToggle` **tidak** memperbarui teks `#info-title`/`#info-text` yang sedang terbuka (hanya `quizTargetEl`). `verify_ar_app.py` tetap lulus karena mengklik hotspot lagi setelah toggle. | `[ZIP]` (dari pembacaan kode; **konfirmasi di browser**) | Perbaikan minimal & bermakna: simpan `currentHotspot` saat panel terbuka; saat toggle bahasa, render ulang panel (dan banner kuis). Tambahkan pemeriksaan di `verify_ar_app.py` yang mengklaim perubahan **tanpa** klik ulang. Catat sebagai perbaikan ketidaksesuaian PDF↔kode. |
| **D4** | Tidak ada gaya CSS yang memakai atribut `data-visible`; kelas `.hotspot.hidden` tidak pernah di-set oleh `app.js`; elemen `label` dibuat tetapi tidak pernah ditambahkan ke DOM (kode mati). Padahal PDF `[PDF h.20]` mengatakan model-viewer "occlusion-culls them automatically". | `[ZIP]`; perilaku model-viewer `[LUAR-PDF]` | Sebelum menguji prediksi oklusi (Lab 3.2), baca dokumentasi `<model-viewer>` tentang atribut `data-visible` pada hotspot dan periksa di DevTools. Tentukan secara empiris apa arti "occlusion-cull" pada versi 3.5.0 (apakah hotspot sekadar diberi atribut atau benar-benar disembunyikan oleh CSS). Jika perlu, tambahkan aturan CSS `:not([data-visible])` agar prediksi dapat diuji secara visual; catat di decision_log. |
| **D5** | `make_temple_glb.py` berkomentar model "sits on a table at a plausible ~46 cm", tetapi bounding box terukur **0.42 m** (0.24 × 0.42 × 0.24 m). | `[DIJALANKAN]` | Gunakan angka terukur (0.42 m) di laporan/README; koreksi komentar jika diubah, catat di changelog. Skala dalam meter sudah sesuai konvensi glTF. |
| **D6** | `README.md` & `requirements.txt` merujuk file di luar ZIP (`Module5_EN.tex`, `../../figures/make_figures_m5.py`, "MASTER Sec …", path `code/Module5`). Dependency `matplotlib` hanya untuk skrip yang tidak ada. | `[ZIP]` | Perbarui README milik pengguna agar hanya merujuk file yang nyata. Pertahankan `matplotlib` (dibutuhkan skrip plot Lab 2.4 buatan pengguna). |
| **D7** | PDF menyebut "~10,000 voxel parameters" `[PDF h.22]`. Pada grid 12³: 1.728 voxel × 4 parameter mentah (1 σ + 3 warna) = **6.912 parameter**. | `[ZIP]` | Di laporan gunakan 6.912 (atau jelaskan bahwa "~10.000" adalah pembulatan kasar dari PDF). |
| **D8** | Cara menjalankan di PDF/README memakai `cd code/Module5`; di ZIP akar adalah `Module5/`. Alur "clean clone" di PDF (`pip install` → `python make_temple_glb.py` → `python tests.py`) mengabaikan bahwa `make_temple_glb.py` berada di `ar_app/` sedangkan `tests.py` di akar. | `[ZIP]` | Tulis perintah bersih di README: `pip install -r requirements.txt`, `python tests.py`, `cd ar_app && python make_temple_glb.py && python -m http.server 8743`. |
| **D9** | `index.html` memuat `model-viewer` dari CDN (butuh internet) — tidak ada salinan lokal. Verifikasi headless gagal tanpa akses `cdn.jsdelivr.net`. | `[ZIP]`, `[DIJALANKAN]` | Dokumentasikan syarat internet. Opsional: salin `model-viewer.min.js` v3.5.0 ke `ar_app/vendor/` agar reproducible/offline (catat lisensi library). Hanya jika dipilih; bukan wajib. |
| **D10** | `index.html` footer menyatakan aset "CC0-equivalent: authored for this course" tetapi starter tidak memiliki file `LICENSE` atau pernyataan lisensi resmi. | `[ZIP]` | Jangan menyalin klaim itu apa adanya sebagai provenance. Tulis provenance yang jujur di README (Bagian 14.3) dan tanyakan pengguna/dosen jika status lisensi starter perlu dipastikan. |
| **D11** | `backward_grid` memulihkan `T = weights / clip(alpha, 1e-8)` sehingga tidak valid bila `alpha < 1e-8`; dan pada `alpha ≥ 1−1e−9` suku "di belakang" diset 0 (secara matematis gradien eksak adalah `T_k·(c_k − B_k)`, lihat Bagian 7.3). Keduanya tidak terpicu oleh test (σ acak ~N(0,1), σ adegan 15). | `[ANALISIS]` | **Jangan refactor.** Catat sebagai keterbatasan di Laporan Analisis (bagian Limitations) dan siapkan jawaban viva. Perbaikan hanya jika dibutuhkan eksperimen dan tetap lolos finite-difference. |
| **D12** | `tests.py::test_view_coverage_diagnose_and_fix` mengasumsikan `gap > 1 dB` pada scene bawaan. Menambah bentuk baru ke `scene_density_color` (Lab 2.1) dapat mengubah selisih itu. | `[ZIP]` | Setelah perluasan scene, jalankan ulang `nerf_bug.py`/`tests.py`. Jika selisih berubah, laporkan angka baru yang jujur; jangan diam-diam mengubah ambang/`NOVEL_ANGLE_DEG` tanpa mencatatnya. |
| **D13** | Loss yang dioptimasi adalah `(1/N_pix)·Σ‖C−C*‖²` (gradien `2·diff/n_pix`), sedangkan "MSE" yang dicetak adalah `Σdiff²/(3·n_pix)` (rata-rata per kanal). Gradien tidak persis gradien MSE yang dicetak (beda faktor 3). | `[ZIP]` | Tidak perlu diubah; sebutkan secara akurat di laporan agar penjelasan loss/gradient/lr konsisten. |
| **D14** | `README` berklaim `Known deviation`: capture nyata/nerfstudio tidak dijalankan. Sesuai PDF `[PDF h.18]`, versi nyata (foto ponsel + COLMAP + GPU) adalah versi "bring-your-own-input" yang dinilai. | `[PDF h.18]` | Lab 1.2 meminta 15–30 foto sendiri; fallback `capture.py` diperbolehkan **dengan pernyataan eksplisit**. Tanpa GPU/COLMAP, jalankan `ns-*` **tidak wajib** (Lab 1.3 "Read, don't run"; Optional Extension tidak dinilai). |
| **D15** | GitHub Pages hanya dapat menyajikan dari akar repo atau folder `/docs` pada branch, sedangkan PDF meminta "Publish `ar_app/`". | `[LUAR-PDF]` — verifikasi di dokumentasi GitHub Pages | Rekomendasi: workflow GitHub Actions yang mengunggah artefak dengan `path: ar_app` (atau pindahkan/salin isi `ar_app/` ke `docs/`, atau repo terpisah). Pengguna yang mengaktifkan Pages (G6). |
| **D16** | PDF menyebut iOS butuh USDZ untuk Quick Look `[PDF h.15]`; `index.html` tidak punya atribut `ios-src` dan repo tidak punya `.usdz`. | `[ZIP]`; perilaku model-viewer `[LUAR-PDF]` | Verifikasi di dokumentasi model-viewer apakah USDZ dibuat otomatis saat runtime di iOS untuk `ar-modes` berisi `quick-look`. Uji di iPhone jika tersedia; jika tidak, tulis sebagai batasan yang belum teruji (jangan mengklaim berhasil). |

---

## 6. Pemetaan Instruksi PDF ↔ Komponen Starter

Kolom status: **D** = sudah didukung starter; **M** = butuh modifikasi kode; **I** = butuh implementasi baru; **E** = butuh eksperimen/pengujian; **V** = butuh bukti visual (placeholder); **T** = butuh jawaban teori/analisis tertulis.

| Butir PDF | Komponen starter | D | M | I | E | V | T | Catatan |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| Prelim Q1(a)(b)(c) | `ray_generator.py`, E1 | ✓ | | | | (✓) | ✓ | hitungan manual (0.8, 0, −1) |
| Prelim Q2(a)(b)(c) | `volume_render.py`, E2 | ✓ | | | | (✓) | ✓ | hitungan manual bobot (0.5, 0.25, 0.25) |
| Prelim Q3(a)(b)(c) | `nerf_toy.py`, `tests.py` | ✓ | | | | (✓) | ✓ | jelaskan finite difference dengan kata sendiri **sebelum** membaca kode |
| Prelim Q4(a)–(d) | — | | | | | | ✓ | riset web; sumber & tanggal nyata |
| Prelim Q5 | `index.html` (ar attrs) | ✓ | | | | | ✓ | 3–4 kalimat |
| Lab 1.1 toolchain | — | | | ✓ | ✓ | (✓) | | jalankan perintah versi |
| Lab 1.2 capture sendiri / fallback | `capture.py` | ✓ | | | | ✓ | ✓ | G2 |
| Lab 1.3 baca nerfstudio | — | | | | | | ✓ | ½ halaman; sumber dibaca nyata |
| Lab 1.4 ray fokal ponsel | `ray_generator.py` | ✓ | | (✓) | ✓ | (✓) | ✓ | skrip kecil/CLI untuk piksel pilihan; G3 |
| Lab 1.5 refleksi insiden | README | | | ✓ | | | ✓ | baris provenance + cek otomatis |
| Lab 2.1a reproduksi E1–E2 | `tests.py` | ✓ | | | ✓ | ✓ | | tampilkan angka, bukan "passed" |
| Lab 2.1b scene asli + capture 8 view | `nerf_toy.scene_density_color`, `capture.py` | | ✓ | | ✓ | ✓ | ✓ | bentuk di dalam [−1,1]³ |
| Lab 2.2 finite-diff + break-it | `tests.py`, `backward_grid` | ✓ | | ✓ | ✓ | ✓ | ✓ | skrip terpisah; tidak merusak `nerf_toy.py` |
| Lab 2.3 diagnose-and-fix | `nerf_bug.py` | ✓ | | | ✓ | ✓ | ✓ | jawaban "sebelum angka" G4 |
| Lab 2.4 perbaikan berbasis pitfall | `VoxelGrid` (init σ) / `nerf_bug.py` | | ✓ | ✓ | ✓ | ✓ | ✓ | pilih ≥1 opsi |
| Lab 3.1 model/konten sendiri | `make_temple_glb.py`, `hotspots.json`, `index.html` | | ✓ | (✓) | ✓ | ✓ | ✓ | G5; catat lisensi/sumber |
| Lab 3.2 prediksi oklusi | `app.js`, `style.css` | | (✓) | | ✓ | ✓ | ✓ | G4; lihat D4 |
| Lab 3.3 publikasi HTTPS | `ar_app/` | | | ✓ | ✓ | ✓ | | G6 |
| Lab 3.4 clean-clone + "Verified" + perangkat | seluruh repo | | | | ✓ | ✓ | ✓ | G7 |
| Lab 3.5 integrasi M3/M4 (1 paragraf) | — | | | | | | ✓ | |
| Lab 3.6 refleksi (½ halaman) | — | | | | | | ✓ | |
| A1–A5 | semua | | | | | ✓ | ✓ | struktur laporan Bagian 11 |

---

## 7. Materi Teori dan Referensi Teknis

Teori di bawah bersumber dari PDF kecuali ditandai `[LUAR-PDF]` atau `[ANALISIS]`. Untuk tiap konsep: penjelasan, tujuan, mekanisme, rumus/variabel, contoh hitung, hubungan ke tugas, dan kesalahan umum.

### 7.1 Pinhole camera dibalik: pembangkitan ray (LO1) `[PDF h.11–12]`

**Konsep & tujuan.** Modul 3 memetakan titik dunia `(x,y,z)` ke piksel lewat segitiga sebangun `(x,y,z) → (d·x/z, d·y/z)` (di PDF Bagian 5: `(fx/−z, fy/−z)` + offset pusat). Operasi ini **membuang kedalaman**: semua titik pada satu garis lewat pusat kamera jatuh ke piksel yang sama. Maka membalikkannya tidak menghasilkan satu titik, melainkan **sebuah arah** (garis): ray `r(t) = o + t·d`. Inilah cara NeRF "melihat" tiap foto latih dan cara ray tracer menembakkan primary ray.

**Rumus** (kamera melihat ke −z, +x kanan, +y atas — konvensi OpenGL/Modul 3):

```
d_cam = ( (u − cx)/f ,  −(v − cy)/f ,  −1 )
r(t)  = o + t·d ,   o = posisi kamera di dunia ,   d = R_cam→world · d_cam  (lalu dinormalisasi bila perlu)
```

- `(u−cx)/f`, `(v−cy)/f`: jarak piksel dari pusat citra dalam "satuan focal-length".
- `−1` pada z: kamera melihat ke −z; bidang citra berada satu satuan focal-length di depan kamera.
- **Tanda minus pada y:** baris piksel `v` bertambah ke **bawah**, sumbu y kamera bertambah ke **atas**. Tanpa pembalikan ini seluruh citra terbalik (upside-down).
- Ray punya **origin dan direction terpisah**: semua ray satu foto berbagi satu origin (posisi kamera) tetapi arahnya berbeda per piksel.

**Contoh E1** `[PDF h.11]`: f=100 px, pp=(320,240), piksel (400,240) ⇒ x=(400−320)/100=0.8; y=−(240−240)/100=0; z=−1 ⇒ **(0.8, 0, −1)**; norma=√1.64=1.2806 ⇒ ternormalisasi **(0.625, 0, −0.781)**.

**Hubungan ke tugas:** Q1, Lab 1.4, A1, `ray_generator.py`, `nerf_toy.generate_rays`.

**Kesalahan umum:** lupa membalik y; lupa normalisasi saat memakai `t` sebagai jarak; salah menggunakan pusat piksel (di `generate_rays` kode memakai `u+0.5, v+0.5`, sedangkan `pixel_to_camera_dir`/E1 memakai koordinat yang diberikan apa adanya — jelaskan perbedaan ini bila relevan); memakai `fx≠fy` tanpa sadar; lupa bahwa `f` dalam **piksel** dan bergantung pada lebar gambar.

**Tambahan `[LUAR-PDF]` — estimasi focal length ponsel dalam piksel (Lab 1.4).** `f_px = f_mm × W_px / W_sensor_mm` (lebar sensor dan lebar citra pada orientasi yang sama). Jika hanya ada `FocalLengthIn35mmFilm` (f35): untuk rasio 3:2 kira-kira `f_px ≈ f35 × W_px / 36`; untuk rasio 4:3 kira-kira `f_px ≈ f35 × W_px / 34.6`. Ini **perkiraan** (diturunkan dari definisi ekuivalen 35 mm berbasis diagonal 43.27 mm) — verifikasi ke sumber. Jika citra di-crop/di-resize/diputar, `f_px` ikut berubah (skala dengan lebar). Titik utama `(cx, cy)` biasanya diasumsikan di pusat citra. **Wajib catat asumsi di laporan.** Hanya pengguna yang tahu modelnya (G3).

Toy renderer: `f = 0.5·W / tan(FOV_deg/2)` (FOV horizontal); untuk W=20, FOV=50° ⇒ f≈21.445 px `[DIJALANKAN]`.

### 7.2 Volume rendering dan compositing front-to-back (LO2) `[PDF h.12–13]`

**Rumus:**

```
α_i = 1 − e^(−σ_i · δ_i)
T_i = Π_{j<i} (1 − α_j)          (T_1 = 1)
C   = Σ_i T_i · α_i · c_i  +  T_N · c_bg ,    T_N = Π_i (1 − α_i)
w_i = T_i · α_i                   (bobot sampel i)
```

- `σ_i` densitas ("seberapa banyak materi"; 0 = kosong, besar = padat); `δ_i` panjang langkah antar sampel; `α_i` opasitas langkah; `T_i` transmittance (fraksi cahaya yang selamat melewati semua sampel yang lebih dekat); `T_i·α_i` bobot akhir.
- **Mengapa bobot = T_iα_i dan bukan α_i saja:** sampel ke-i hanya berkontribusi jika cahaya **sampai** ke sana (T_i) **dan** diserap/dipancarkan di sana (α_i). Tanpa T_i, sampel di belakang objek opak tetap "terlihat" (kesalahan oklusi).
- **Sifat:** semua bobot ≥ 0 dan Σw_i + T_N = 1 (rata-rata konveks; tidak lebih/kurang). Sisa `T_N` memperlihatkan latar.
- **Batas σ:** σ→0 ⇒ α→0: transparan, ray menembus (ruang kosong), T tidak berkurang. σ→∞ ⇒ α→1: opak; semua sampel di belakangnya mendapat T=0. Permukaan keras (dunia z-buffer Modul 3) hanyalah kasus batas σ→∞ — **tidak perlu cabang `if hit_surface`.**
- **σ negatif** (untuk jawaban Q3b `[ANALISIS]`): α = 1−e^(−σδ) < 0 ⇒ opasitas negatif; (1−α) > 1 ⇒ T_{i+1} = T_i(1−α_i) membesar (cahaya "bertambah"); bobot bisa negatif/>1; Σbobot≠konveks; warna keluar [0,1]; untuk σ sangat negatif e^(−σδ) meledak (overflow). Karena itu σ dipaksa ≥ 0 (softplus).

**Contoh E2** `[PDF h.12]`: α=(0.5, 0.5, 1.0), warna merah, hijau, biru ⇒ T=(1, 0.5, 0.25); w=(0.5, 0.25, 0.25); bobot latar = 0.25×(1−1)=0; Σ=1; warna = 0.5(1,0,0)+0.25(0,1,0)+0.25(0,0,1) = **(0.5, 0.25, 0.25)**. (Sampel 1–2: σ=1, δ=ln2≈0.693 ⇒ α=0.5.)

**Di kode:** `volume_render.composite` (loop, 1 ray) dan `nerf_toy._composite_image` (vektor: `T = cumprod([1, 1−α_{<N}])`, `bg_weight = T[-1]·(1−α[-1])`). Latar toy = putih `(1,1,1)`.

**Kesalahan umum:** mengabaikan T; menjumlahkan α langsung; lupa δ pada α; lupa suku latar; salah urutan front-to-back (harus dari kamera ke luar).

### 7.3 Renderer diferensiabel dari nol dan gradient descent (LO3, LO4, LO5) `[PDF h.13–14, 19, 22]`

**Parameterisasi.** Tiap voxel menyimpan `σ_raw` dan `c_raw` (bilangan real bebas). Aktivasi:

```
σ = softplus(σ_raw) = ln(1 + e^σ_raw)      softplus'(x) = sigmoid(x)
c = sigmoid(c_raw)  = 1 / (1 + e^(−c_raw)) sigmoid'(x)  = sigmoid(x)(1 − sigmoid(x))
```

Alasan: σ harus ≥ 0 dan warna ∈ [0,1]; optimizer bebas bergerak, fungsi aktivasi tetap (terdiferensiasi) yang menegakkan batas. σ_raw=0 ⇒ σ=ln2≈0.693 (awal "kabut netral"); c_raw≈0 ⇒ c≈0.5 (abu-abu). Pola umum: reparameterisasi variabel terbatasi lewat fungsi tetap yang diferensiabel, bukan membatasi optimizer `[PDF h.23]`.

**Derivasi gradien** (untuk satu piksel dengan `C = Σ_i T_iα_i c_i + T_N c_bg`):

```
∂C/∂c_i  = w_i
∂C/∂α_k  = T_k c_k − [ Σ_{i>k} T_i α_i c_i + T_N c_bg ] / (1 − α_k)
```

Arti: kontribusi langsung sampel k, dikurangi (suku ter-rescale) semua yang ada di belakangnya, karena menaikkan α_k juga **menghalangi** apa yang datang kemudian. Penjelasan turunan `[ANALISIS, konsisten dengan PDF]`: suku k memberi `T_k c_k`; untuk i>k, `T_i` memuat faktor `(1−α_k)` sehingga turunannya `−T_iα_ic_i/(1−α_k)`; demikian juga `T_N`.

Rantai ke parameter:

```
α = 1 − e^(−σδ)   ⇒  ∂α/∂σ = δ·e^(−σδ) = δ(1 − α)
∂L/∂σ_raw = (∂L/∂α)·δ(1−α)·sigmoid(σ_raw)
∂L/∂c_raw = (∂L/∂c)·c(1−c)
```

**Implementasi `nerf_toy.backward_grid`** `[ZIP, PDF h.19]`: `T` dipulihkan dari `weights/clip(alpha,1e-8)`; `wc_dot = w·(c·d_image)`; `suffix_i = Σ_{j>i} w_j(c_j·d_image)` dihitung sebagai **reverse cumulative sum** (`cumsum` pada array terbalik, dibalik lagi, dikurangi `wc_dot` sendiri); `bg_dot = bg_weight·(c_bg·d_image)`; `d_alpha = d_alpha_direct − (suffix + bg_dot)/clip(1−α, 1e−6)`; bila `α ≥ 1−1e−9` suku "belakang" diset 0; lalu rantai ke `σ_raw` dan `c_raw`; gradien di-*scatter-add* ke voxel dengan `np.add.at`.

**Catatan `[ANALISIS]` (untuk limitations/viva).** Karena `R_k = Σ_{i>k}T_iα_ic_i + T_Nc_bg = (1−α_k)·T_k·B_k` dengan `B_k` tidak bergantung pada α_k, gradien eksak adalah `∂C/∂α_k = T_k (c_k − B_k)` tanpa singularitas. Pembagian oleh `(1−α_k)` di kode adalah cara implementasi yang memerlukan penanganan khusus saat α≈1 (PDF §12.4: "clamp before dividing"); penanganan kode (set suku belakang = 0 pada α≈1) adalah pendekatan yang tidak terpicu pada data uji. **Jangan mengubah ini kecuali eksperimen memerlukannya.**

**Loss & training** `[ZIP]`: gradien memakai `d_image = 2·diff/n_pix` (n_pix = W·H·jumlah view) ⇒ gradien `(1/N_pix)·Σ‖C−C*‖²`; "MSE" yang dicetak = `Σdiff²/(3·n_pix)`. Update: `param ← param − lr · ∂L/∂param` (gradient descent polos, full-batch, semua view per iterasi, lr=100). Jumlah parameter grid 12³: 6.912. Lookup **nearest-voxel** (bukan trilinear) → rekonstruksi blocky, backward cukup scatter-add ke 1 voxel per sampel.

**Verifikasi gradien dengan finite difference (Q3c, LO4)** `[PDF h.14]`: untuk satu parameter p, hitung `(L(p+ε) − L(p−ε)) / (2ε)` (selisih tengah, galat O(ε²)) dan bandingkan dengan gradien analitik; ulangi pada beberapa voxel acak dan kanal; laporkan galat terburuk. Di `tests.py`: ε=1e−4, ambang 1e−6; hasil audit `4.66e−11`. Gradien turunan adalah *klaim*, bukan fakta — verifikasi internal diperlukan karena tidak ada pustaka autodiff pembanding. Ekuivalen modern: `torch.autograd`/`jax.grad` memberi gradien otomatis `[PDF h.19]`.

**Break-it-on-purpose (Lab 2.2):** ubah rumus secara sengaja (mis. buang suku `suffix`/`bg_dot`, sehingga `d_alpha = d_alpha_direct`) dan tunjukkan pemeriksaan **gagal keras** — membuktikan tes punya "gigi", bukan lulus secara kebetulan.

**Pitfall σ_raw terlalu negatif (LO5/Lab 2.4 opsi A)** `[PDF h.21]`: init σ_raw=−5 ⇒ `softplus'(−5)=sigmoid(−5)≈0.0067`, gradien ke σ_raw teredam ~150× sejak langkah awal; loss nyaris tidak bergerak meski gradien tidak nol. Mulai di titik netral (σ_raw=0). README penulis mengklaim (pada mesin mereka): −5.0 ⇒ loss 0.1107→0.1100 (300 iter) vs 0 ⇒ 0.137→0.009 (800 iter) — **ini klaim yang harus direproduksi sendiri, bukan disalin.**

**PSNR:** `PSNR = 10·log10(1/MSE)` (rentang data 1.0). Makin tinggi makin mirip; selisih ~3 dB ≈ MSE berubah 2×. Skala toy: train ~20 dB, novel ~10–14 dB (titik pembahasan: perbandingan **relatif**, bukan fotorealisme) `[ZIP README]`.

**Konsep NeRF (LO3, untuk Q3a / jawaban tertulis)** `[PDF h.7, 13]` + tambahan `[LUAR-PDF]` (Mildenhall et al., ECCV 2020 — kutip dari sumber): NeRF merepresentasikan adegan sebagai medan kontinu yang memetakan posisi (dan arah pandang) ke densitas dan warna; render memakai persis compositing di Bagian 7.2; inovasi NeRF bukan renderer-nya (sudah dipakai di CT/MRI) melainkan membuat **tiap langkah diferensiabel** sehingga σ dan c dapat **dipelajari** dengan gradient descent agar render cocok dengan foto. Pada NeRF asli, medan itu adalah jaringan saraf (MLP) berpositional-encoding; di modul ini diganti grid voxel agar backward-nya dapat diturunkan dengan tangan.

### 7.4 Generalisasi, held-out view, dan view coverage (LO5, LO6) `[PDF h.16, 22]`

- Model yang cocok dengan view latih belum tentu benar untuk sisi lain objek. **Selalu tahan (hold out) ≥1 view dan laporkan PSNR-nya terpisah.**
- **Jumlah ≠ cakupan.** Sepuluh foto dari titik hampir sama memberi info 3D nyaris sama dengan satu foto. Yang penting adalah sebaran sudut (dan jarak/tinggi pada capture nyata).
- Eksperimen `nerf_bug.py`: BUGGY 2 view [0°,20°] cocok pada view latihnya (train 21.03 dB — bahkan sedikit lebih tinggi daripada model 8 view, 19.49 dB, karena lebih sedikit yang dijelaskan) tetapi novel 190° hanya 9.30 dB; FIXED 8 view tersebar: novel 12.02 dB ⇒ **+2.71 dB** `[PDF h.16, DIJALANKAN]`. Bug **tidak terlihat** jika hanya memeriksa kualitas view latih; ini alasan pipeline NeRF selalu punya validation view.
- Sudut novel dipilih jauh dari klaster (190°). README mencatat bahwa memakai novel 22.5° untuk kedua model awalnya menyesatkan karena 22.5° hanya 2.5° dari view 20° model 2-view `[ZIP README]` — contoh bahwa **pemilihan view evaluasi memengaruhi kesimpulan**.
- **Jangan memakai sudut novel sebagai view latih** (kebocoran data/leakage) pada eksperimen view ke-3.
- Analogi dunia nyata: floaters/collapse pada NeRF dengan sedikit pose atau baseline sempit.

### 7.5 NeRF tooling nyata (LO3, Lab 1.3) `[PDF h.18]`

Perintah resmi di PDF (butuh COLMAP + GPU CUDA; **tidak dijalankan** di host penulis dan tidak wajib dijalankan):

```
ns-process-data images --data your_photos/ --output-dir processed/
ns-train nerfacto --data processed/
ns-render camera-path --load-config outputs/.../config.yml --camera-path-filename path.json
instant-ngp processed/        # alternatif lebih cepat (NVlabs/instant-ngp)
```

Spline kamera Modul 4 setara jalur pelatihan/render NeRF `[PDF h.5]`. Untuk Lab 1.3 baca halaman dokumentasi nerfstudio "Camera Models" atau "Nerfacto" (setengah halaman): sebutkan **satu** perbedaan representasi kamera dibanding `ray_generator.py` (mis. distorsi per piksel, model non-pinhole) dan **mengapa kamera ponsel nyata membutuhkannya**. Kutip URL dan tanggal akses nyata.

### 7.6 Augmented Reality dengan `<model-viewer>` (LO8) `[PDF h.15, 20–21, 23]`

- **Markerless (SLAM-based):** kamera + sensor gerak perangkat membangun pemahaman 3D ruangan (bidang, kedalaman) dan menjangkarkan model ke permukaan terdeteksi (ARCore Android, ARKit iOS); atribut `ar` pada `<model-viewer>` memicunya otomatis.
- **Marker-based:** pola cetak (fiducial mirip QR) memberi tahu posisi dan ukuran model; lebih sederhana tetapi butuh marker fisik.
- **Skala dunia nyata:** satuan glTF/GLB = **meter**. Model yang dibuat dalam "world units" abstrak (mis. kuil Modul 3/4) akan tampak miniatur/raksasa saat dijangkarkan. `ar-scale="fixed"` mengunci ukuran asli dan mencegah pengguna mengubah ukuran tak wajar. Model starter terukur 0.24×0.42×0.24 m (D5).
- **Satu tag, tiga teknologi:** Android Chrome → Scene Viewer (langsung `.glb`); iOS Safari → Quick Look (butuh USDZ; lihat D16); browser berkemampuan WebXR → in-page WebXR Device API.
- **Syarat HTTPS** (atau localhost) agar tombol AR aktif; HTTP via IP LAN dapat membuat tombol tidak berfungsi pada sebagian Android `[PDF h.21]`.
- **Hotspot:** `app.js` membuat satu `<button>` per entri `hotspots.json` ber-slot `hotspot-<id>` dengan `data-position` dan `data-normal`; `<model-viewer>` memposisikannya. Klaim PDF: oklusi di-*cull* otomatis — lihat D4 untuk verifikasi empiris.
- **Kegagalan umum** `[PDF h.21]`: membuka `index.html` lewat `file://` (fetch JSON diblokir) → selalu serve via http; hotspot melayang karena `position/normal` ditulis pada satuan/koordinat berbeda dari `.glb` → regenerasi keduanya dari satu skrip; tombol AR tidak berfungsi tanpa HTTPS.
- **glTF/GLB = "JPEG-nya 3D":** format ringkas, berisi mesh, material, dan (di tempat lain) animasi/skinning (rig Modul 4) `[PDF h.23]`.
- **Alasan memakai `<model-viewer>`** `[PDF h.15]`: yang dinilai adalah apa yang dibangun di atasnya (hotspot, tombol AR, konten, skala, provenance), bukan *plumbing* AR.

### 7.7 Provenance, lisensi, dan konsen (LO7) `[PDF h.10, 22, 24]`

PDF mewajibkan merangkum dua insiden bertanggal:
1. **Provenance aset AI:** backlash ArtStation "No AI Art" dan kebijakan *opt-out tagging* platform (**Desember 2022**; dilaporkan mis. The Verge, Kotaku).
2. **Konsen pemindaian warisan budaya:** rilis scan 3D patung dada Nefertiti oleh **Nora Al-Badri & Jan Nikolai Nelles (2016)**, yang dilaporkan diambil diam-diam di Neues Museum Berlin, dan debat publik tentang siapa boleh memindai/menerbitkan ulang artefak budaya (mis. The Guardian, Hyperallergic, 2016).

Hal di atas adalah semua yang dinyatakan PDF. **Rincian faktual lain (tanggal tepat, isi kebijakan, praktik yang kemudian diadopsi komunitas) tidak ada di PDF dan harus diambil dari artikel yang benar-benar dibaca agent** — jangan ditulis dari ingatan. Jika tidak ada akses web: tandai `[TIDAK-TERSEDIA]` dan minta pengguna menyediakan sumber.

Pitfall terkait `[PDF h.22]`: aset tanpa provenance tercatat adalah liabilitas; **satu baris di README setiap kali** tidak berbiaya, dan menghilangkannya sangat mahal.

---

## 8. Instruksi Praktikum Lengkap (urutan dan hierarki sesuai PDF)

Terjemahan di bawah dibuat setia pada maksud PDF; istilah teknis dipertahankan. Setiap butir diikuti **panduan agent** (`▶`).

### 8A. Preliminary Study (Pre-Module) `[PDF h.9–10]`

**Ketentuan:** kirim **sebelum lab**; **minimal 4 halaman**, spasi **1.5**, **kata-kata sendiri**, **diagram**, **contoh hitung kecil**. Kutip: Mildenhall et al., *"NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis"* (ECCV 2020); Marschner & Shirley (edisi 5) Bab 4 (Ray Tracing) dan Bab 13 (kamera); dokumentasi `<model-viewer>` dan WebXR.

**Q1. Ray generation.**
- **Q1.(a)** Modul 3 memproyeksikan `(x, y, z) → (dx/z, dy/z)`. Tuliskan dengan kata-kata sendiri mengapa membangkitkan ray untuk sebuah piksel adalah "kebalikan" operasi itu, dan mengapa hasilnya sebuah **arah**, bukan sebuah titik.
- **Q1.(b)** Dengan tangan: focal length f = 100 px, principal point (320, 240), piksel (400, 240). Hitung arah ray ruang-kamera (tidak dinormalisasi).
- **Q1.(c)** Mengapa komponen y pada rumus piksel→ray biasanya dinegasikan terhadap baris piksel mentah?

**Q2. Volume rendering.**
- **Q2.(a)** Jelaskan α = 1 − e^(−σδ) dengan kata sendiri: apa arti fisis σ → 0? Apa arti σ → ∞?
- **Q2.(b)** Definisikan transmittance T_i dalam **satu kalimat**, dan jelaskan mengapa bobot compositing sampel i adalah T_iα_i, bukan α_i saja.
- **Q2.(c)** Dengan tangan: tiga sampel sepanjang ray dengan α = (0.5, 0.5, 1.0) dan warna merah, hijau, biru (berurutan). Hitung bobot compositing dan warna piksel akhir.

**Q3. Differentiable rendering dan gradient descent.**
- **Q3.(a)** Dengan kata sendiri: apa arti renderer "differentiable", dan mengapa itu memungkinkan **belajar** sebuah adegan, bukan hanya menggambarnya?
- **Q3.(b)** Mengapa densitas yang dipelajari harus dipaksa non-negatif (mis. dengan softplus), dan mengapa warna yang dipelajari harus dipaksa ke [0, 1] (mis. dengan sigmoid)? Apa yang terjadi pada α = 1 − e^(−σδ) bila σ dibiarkan negatif?
- **Q3.(c)** Bagaimana Anda memeriksa — tanpa memercayai derivasi begitu saja — bahwa rumus gradien hasil hitung tangan benar? (Persis yang dikerjakan `tests.py` — jelaskan metodenya dengan kata sendiri **sebelum membaca kodenya**.)

**Q4. Insiden nyata bertanggal — provenance aset AI dan konsen pemindaian warisan budaya.** Baca keduanya dan ringkas masing-masing:
- *AI-asset provenance.* Catatan bertanggal tentang backlash "No AI Art" di ArtStation dan kebijakan *opt-out tagging* platform itu setelahnya (Desember 2022; dilaporkan mis. The Verge dan Kotaku).
- *Heritage-scanning consent.* Rilis tahun 2016 oleh Nora Al-Badri dan Jan Nikolai Nelles atas scan 3D patung dada Nefertiti, yang dilaporkan diambil diam-diam di Neues Museum Berlin, dan debat publik tentang siapa yang boleh memindai dan menerbitkan ulang artefak budaya (dilaporkan mis. The Guardian dan Hyperallergic, 2016).
- **Q4.(a)** Dengan kata sendiri: apa yang membuat masing-masing kasus kontroversial — teknologinya itu sendiri, atau tiadanya kesepakatan tentang konsen dan atribusi?
- **Q4.(b)** Sebutkan **satu praktik konkret** (field lisensi, pernyataan *captured-with*, kebijakan opt-in/opt-out) yang dituju komunitas masing-masing insiden setelahnya.
- **Q4.(c)** Usulkan **satu baris** yang harus dimuat `README.md` Case Study Anda agar penilai tidak perlu bertanya "dari mana aset ini berasal?".
- **Q4.(d)** Tanggal dan sumber.

**Q5. Dasar-dasar Augmented Reality.** Dalam tiga atau empat kalimat, jelaskan perbedaan anchoring AR **marker-based** dan **markerless (SLAM-based)**, dan mengapa **skala dunia nyata** (bukan hanya bentuk) penting untuk menempatkan model secara meyakinkan di meja atau lantai.

**Kriteria penilaian Prelim** `[PDF h.10]`: ketepatan arah ray manual (Q1b) dan compositing (Q2c); penalaran differentiability/activation (Q3b); praktik provenance yang diusulkan (Q4c).

▶ **Panduan agent (Fase 2):**
1. Jawaban ditulis di `laporan/01_preliminary_study.md` dengan penomoran **persis** Q1.(a)…Q5. Panjang minimal setara **≥ 4 halaman pada spasi 1.5** (target ≥ ~2.000 kata di luar kode/tabel; verifikasi jumlah halaman setelah ekspor ke Word — Markdown tidak dapat menjamin; beri tahu pengguna untuk mengatur spasi 1.5 saat ekspor).
2. **Q1(b)** dan **Q2(c)** harus memuat langkah hitung lengkap (lihat Contoh E1/E2, Bagian 7.1–7.2) dan hasil yang cocok dengan `ray_generator.py`/`volume_render.py`. Kebenaran kedua soal ini dinilai langsung.
3. **Q3(b)** harus menyebut: σ negatif ⇒ α negatif ⇒ transmittance >1/bobot negatif ⇒ tidak fisis; softplus menjamin σ>0, sigmoid menjamin c∈(0,1); juga gradien melalui aktivasi (softplus′=sigmoid; sigmoid′=s(1−s)).
4. **Q3(c)**: tulis metodenya (central finite difference, perturbasi ±ε, bandingkan terhadap gradien analitik, beberapa voxel acak, galat terburuk) **tanpa mengutip kode** — jelaskan dengan kata sendiri, baru kemudian (opsional) merujuk `tests.py`.
5. **Q4**: lakukan riset web nyata (≥2 sumber per insiden bila memungkinkan; sumber yang disebut PDF: The Verge, Kotaku, The Guardian, Hyperallergic). Ringkas dengan kata sendiri; kutipan langsung maksimal sangat pendek dan berbingkai sumber; sertakan tanggal dan URL **yang benar-benar dibaca**. Q4(c): satu baris README konkret (lihat template Bagian 14.3). Bila tidak ada akses web → `[TIDAK-TERSEDIA]`, minta pengguna.
6. **Diagram**: gunakan diagram teks (ASCII) di blok kode (mis. ray dari kamera melewati bidang citra; garis ray dengan sampel dan T turun) **ditambah** placeholder P-01…P-03 (Bagian 12) bila pengguna ingin diagram gambar tangan/digital.
7. Daftar pustaka: Mildenhall et al. (2020); Marschner & Shirley (5e) Bab 4 & 13; dokumentasi `<model-viewer>`; dokumentasi WebXR Device API; artikel insiden. Format sitasi konsisten (mis. APA/IEEE) — pilih satu dan catat.

---

### 8B. Lab 1 — *Bring Your Own Capture (or the Fallback) + Read nerfstudio + Incident Reflection* `[PDF h.24]`

**Tujuan:** input multi-view milik sendiri (atau fallback terdokumentasi), terhubung ke tool nyata dan insiden nyata.

1. **Catat toolchain:** OS, versi Python, browser yang dipakai menguji AR app, tanggal.
2. **Bawa capture sendiri.** Ambil **15–30 foto** berjalan mengitari **satu objek kecil atau sudut bangunan**, tersebar pada rentang sudut seluas yang bisa dijangkau. Jika tidak bisa, gunakan ring 8-view sintetis `capture.py` **dan nyatakan hal itu**.
3. **Baca, jangan jalankan.** Baca halaman dokumentasi nerfstudio "Camera Models" atau "Nerfacto". Setengah halaman: sebutkan **satu** cara representasi kameranya berbeda dari `ray_generator.py` (mis. distorsi per piksel, model non-pinhole) dan **mengapa kamera ponsel nyata membutuhkannya**.
4. **Telusuri pinhole dengan tangan.** Dengan focal length perkiraan ponsel Anda dalam piksel (estimasi dari data EXIF atau spesifikasi sensor + lebar gambar), hitung arah ray untuk **satu piksel pilihan Anda** dengan tangan, lalu konfirmasi dengan `ray_generator.py`.
5. **Akurasi punya taruhan — refleksi kasus (±½ halaman).** Dengan insiden ArtStation (Des 2022) dan scan Nefertiti (2016) (Prelim Q4): **(a)** nyatakan, satu kalimat masing-masing, apa yang berubah setelahnya dalam cara komunitas terdampak memperlakukan provenance/konsen; **(b)** tulis **baris provenance persis** yang akan Anda taruh di `README.md` Anda untuk aset yang dipakai di Lab 3; **(c)** sebutkan **satu pemeriksaan otomatis** (field README wajib, CI lint) yang dapat menangkap baris provenance yang hilang sebelum rilis. Sebut tanggal dan sumber.

▶ **Panduan agent:**
- **1.** Jalankan `python --version`, `python -c "import numpy; print(numpy.__version__)"`, `pip list` (numpy, pygltflib, playwright bila ada), `date`; tanya pengguna OS + browser (G1). Simpan di `evidence/lab1/toolchain.txt` dan tabel pada laporan.
- **2.** Gerbang **G2**. Jika pengguna punya foto: simpan metadata (jumlah, objek, sebaran sudut perkiraan, rentang tinggi/jarak) di laporan; **jangan membuat foto**. Pipeline COLMAP/GPU tidak wajib; jika tidak digunakan, jelaskan bahwa foto sendiri didokumentasikan sebagai input *bring-your-own* dan rekonstruksi toy memakai fallback sintetis (atau, bila pengguna ingin, siapkan jalur *opsional* — tidak dinilai — Optional Extension). Jika fallback: tulis kalimat pernyataan fallback yang jelas di laporan dan README.
- **3.** Gunakan web search/fetch untuk membaca halaman nerfstudio sungguhan; catat URL dan tanggal akses. Jawab dalam ±½ halaman, konkret: *apa* beda (mis. parameter distorsi radial/tangensial, model kamera fisheye) dan *mengapa ponsel butuh* (lensa tidak ideal; wide-angle). Jika tak ada akses web → `[TIDAK-TERSEDIA]`.
- **4.** Gerbang **G3**. Setelah pengguna memberi model ponsel, `f_mm`/sensor atau f35, dan lebar gambar px: hitung `f_px` (Bagian 7.1; tampilkan asumsi), pilih bersama pengguna satu piksel `(u,v)`, **tulis langkah hitung manual lengkap** di laporan, lalu buat skrip kecil `lab1_my_pixel_ray.py` yang memanggil `pixel_to_camera_dir()` (tanpa mengubah file starter) dengan parameter CLI dan mencetak arah tak-ternormalisasi + ternormalisasi (≥3 desimal) ke `evidence/lab1/my_pixel_ray.txt`. Bandingkan kedua hasil; **A1 meminta ≥ 3 desimal**.
- **5.** Draf (a)(b)(c) di `laporan/02_laporan_analisis.md` bagian Lab 1; tandai `⚠ KONFIRMASI PENGGUNA`. Baris provenance (b) harus **identik** dengan baris yang akhirnya ada di `README.md`. Pemeriksaan otomatis (c): implementasikan nyata bila ringan, mis. `check_provenance.py` yang gagal bila README tidak memuat field `Provenance:`/`License:`/`Source:`; jalankan dan simpan transkripnya (opsional namun meningkatkan nilai "Pemanfaatan aset").

---

### 8C. Lab 2 — *Ray/Compositing/Gradient From Scratch, and Diagnose-and-Fix* `[PDF h.24–25]`

**Tujuan:** implementasikan dan verifikasi renderer dari nol, lalu diagnosis kegagalan rekonstruksi yang nyata.

1. **Dari nol (hanya NumPy).**
   - Reproduksi Contoh **E1–E2** persis.
   - Perluas `nerf_toy.scene_density_color` dengan **satu bentuk asli** (mis. objek kecil kedua di samping candi) dan render ulang capture 8-view milik Anda atas adegan itu.
2. **Verifikasi gradien.** Jalankan pemeriksaan finite-difference `tests.py`; laporkan **ketidakcocokan terburuk**. Lalu **rusak formula backward secara sengaja** (mis. buang suku `suffix`) dan tunjukkan bahwa pemeriksaan kini **gagal keras** — memastikan tes benar-benar menangkap kesalahan nyata, bukan lulus secara konstruksi.
3. **Diagnose and fix (`nerf_bug.py`).** *Sebelum* membaca angka versi fixed: dengan hanya kurva MSE latih 2-view dan PSNR view latihnya, apakah Anda akan curiga ada masalah? Sekarang lihat PSNR novel-view. Tulis dengan kata sendiri mengapa kualitas view latih saja **tidak cukup** sebagai bukti, lalu konfirmasi peningkatan **> 1 dB** dari penyebaran view.
4. **Terapkan ≥ 1 perbaikan yang digerakkan oleh pitfall.** Salah satu: inisialisasi ulang `sigma_raw` pada beberapa nilai berbeda dan **plot** seberapa cepat MSE latih turun untuk masing-masing (mengonfirmasi pitfall crushed-gradient §12 secara numerik); **atau** tambahkan view ke-3 yang "intermediate" pada set 2-view buggy dan ukur seberapa banyak PSNR novel-view pulih.

▶ **Panduan agent (Fase 3–4):**

**2-1a (E1–E2).** Keluaran nyata `ray_generator.py`, `volume_render.py`, dan baris-baris `tests.py` yang terkait disimpan di `evidence/lab2/e1_e2_output.txt`. Laporan menampilkan **angka** (ray (0.625, 0, −0.781); bobot (0.5, 0.25, 0.25); warna (0.5, 0.25, 0.25)), bukan sekadar "passed".

**2-1b (scene asli).** Edit `nerf_toy.py` secara minimal: tambahkan struktur data bentuk baru (mis. daftar `_EXTRA` atau fungsi kecil) yang dipakai oleh `scene_density_color` **tanpa mengubah** perilaku scene bawaan secara tak sengaja. Syarat teknis: bentuk harus **seluruhnya di dalam kubus [−1,1]³** (extent grid) dan di dalam jangkauan `near=1…far=5` dari kamera ring (radius 3); beri `SCENE_SIGMA` yang konsisten dan warna berbeda agar terlihat. Lalu: `python capture.py` (menimpa data/pusaka_capture dengan scene baru; **simpan salinan baseline** `data/pusaka_capture_baseline/` bila ingin membandingkan); `python fit_nerf_toy.py` (laporkan train/novel PSNR **baru**); `python nerf_bug.py` dan `python tests.py` (lihat D12: gap > 1 dB harus tetap benar atau dilaporkan jujur). Alasan bentuk yang dipilih dan dampaknya didokumentasikan di `decision_log.md`. Bentuk **harus asli** (bukan meniru contoh PDF secara persis tanpa variasi bermakna). Konsep tambahan: bentuk dan ukuran apa yang secara fisik diwakilinya; apakah sisi tertentu tertutup (oklusi) saat dilihat dari sebagian sudut ring.

**2-2 (gradien).** (i) Jalankan `python tests.py`; catat `max|err|` mesin pengguna (rujukan audit: 4.66e−11). (ii) Break-it: buat skrip terpisah `lab2_break_gradient.py` yang **tidak mengubah** `nerf_toy.py`: salin logika `backward_grid` dengan sakelar yang membuang suku `suffix + bg_dot` (atau memakai `monkeypatch` pada fungsi lokal), jalankan pemeriksaan finite-difference yang sama (gunakan kembali setup `tests.py::test_backward_matches_finite_difference`), tangkap `AssertionError`, cetak `max|err|` yang besar. Simpan transkrip gagal di `evidence/lab2/break_gradient_output.txt`. Jelaskan: *apa yang gagal*, *mengapa* (gradien tidak lagi memperhitungkan efek oklusi ke sampel di belakang), dan *mengapa ini membuktikan tes punya gigi*. Pastikan versi benar tetap hijau setelahnya (`python tests.py`).

**2-3 (diagnose-and-fix).** Urutan jujur: (1) tulis **dulu** jawaban "apakah akan curiga" berdasarkan hanya kurva MSE & PSNR train 2-view (⚠ KONFIRMASI PENGGUNA — G4; refleksi pribadi); (2) jalankan `python nerf_bug.py`; (3) catat keluaran penuh di `evidence/lab2/nerf_bug_output.txt`; (4) tulis penjelasan mengapa training-view quality bukan bukti cukup (train 2-view ≥ train 8-view tetapi novel jauh lebih buruk) dan konfirmasi selisih **> 1 dB** dengan angka mesin pengguna. Hubungkan ke pitfall §12.2–12.3 (Bagian 7.4).

**2-4 (≥ 1 perbaikan berbasis pitfall).** Kerjakan **opsi A** (dan boleh juga B untuk memperkuat "kualitas hasil"):
- **Opsi A — init `sigma_raw`.** Tambahkan parameter `sigma_init: float = 0.0` ke `VoxelGrid.__init__` (default **mempertahankan** perilaku lama; `sigma_raw = np.full(..., sigma_init)`). Buat `lab2_sigma_init_sweep.py`: untuk setiap `sigma_init ∈ {−5, −2, 0, 2}` (boleh ditambah), latih grid identik (seed, view, LR=100, iterasi sama, mis. 300–500) dengan `log_every` kecil (mis. 10–25) agar kurva MSE punya cukup titik; cetak **tabel MSE per iterasi** dan PSNR akhir; simpan ke `evidence/lab2/sigma_init_sweep.csv|txt`. **Plot**: skrip menyediakan opsi `--save evidence/lab2/lab2_sigma_init_mse_curves.png`, namun **default tidak menyimpan gambar** (agent tidak membuat gambar bukti; pengguna yang menjalankan opsi simpan — placeholder L2-08). Laporan memuat **tabel angka nyata** + kesimpulan: apakah −5 mandek? seberapa lambat? (korelasikan dengan `sigmoid(−5)≈0.0067`). Jangan menyalin klaim README; gunakan angka sendiri.
- **Opsi B — view ke-3.** Skrip `lab2_third_view.py`: set 2-view buggy `[0, 20]` + satu sudut ketiga **bukan 190°** (hindari leakage); sapuan beberapa sudut (mis. 60, 100, 140, 160) dengan novel tetap 190°; laporkan PSNR novel masing-masing dan seberapa banyak pulih dibanding 9.30 dB (rujukan) dan 12.02 dB (8 view). Catat apa arti "intermediate" yang dipilih di decision_log.
- Dampaknya wajib tertulis: kemungkinan kaitan ke pitfall §12 dan mengapa perbaikan itu bekerja.

---

### 8D. Lab 3 — *Your Own Model in AR + Decision-with-Prediction + Ship* `[PDF h.25–26]`

**Tujuan:** halaman AR yang berfungsi, dibangun atas subjek/aset sendiri, dan keputusan yang dibela.

1. **Bawa model atau konten sendiri.** Salah satu: **(a)** ganti `assets/pusaka_temple.glb` dengan model gratis/CC0/AI-generated milik Anda sendiri (catat **lisensi dan sumber**) dan tulis `hotspots.json` Anda sendiri untuknya; **atau (b)** pertahankan candi dan tulis **5 hotspot baru** dengan konten edukasi hasil riset Anda sendiri pada **tema berbeda** (catat sumber Anda).
2. **Keputusan dengan prediksi tertulis.** *Sebelum* menguji: prediksikan bagian model mana yang **paling sulit** di-occlusion-cull dengan benar oleh `<model-viewer>` sebagai hotspot (mis. bagian yang sering tersembunyi di belakang bagian lain dari sudut kamera default), dan **mengapa**. Uji; rekonsiliasi.
3. **Ship / serve / expose.** Publikasikan `ar_app/` ke **GitHub Pages** (HTTPS wajib agar AR aktif di perangkat). Deliverable adalah **URL**; penilai membukanya di ponsel mereka dan mengetuk "View in your space".
4. **Reproduce-from-clean.** Fresh clone → `pip install -r requirements.txt` → `python make_temple_glb.py` → `python tests.py` hijau → `python -m http.server` menampilkan app. Catat baris **"Verified"**, termasuk **perangkat fisik** tempat AR diuji.
5. **Integrasi (capstone dry run).** Dalam **satu paragraf**, jelaskan bagaimana Anda mengganti candi prosedural dengan model bertekstur Modul 3 atau scene rigged/animasi Modul 4 pada halaman AR yang sama — apa yang **harus berubah** (format file, skala, posisi hotspot) dan apa yang **tidak** (shell HTML/JS).
6. **Refleksi (½ halaman).** Apa yang `<model-viewer>` ambil alih dari tangan Anda (sesi AR itu sendiri, handoff lintas platform), dan apa yang **masih harus Anda benarkan sendiri** (konten, skala, provenance, penempatan hotspot)?

▶ **Panduan agent (Fase 3–6):**

**3-1 (G5).** Tanyakan pilihan (a)/(b). *Default aman bila pengguna tidak punya model*: (b) — 5 hotspot baru bertema berbeda (mis. relief, arca, gapura, kala-makara, ornamen candi — **hanya contoh; tema ditentukan pengguna**) dengan teks EN+ID bilingual hasil riset; **catat sumber** tiap klaim (nama, URL, tanggal akses); jangan menyajikan klaim spesifik situs yang tak bersumber (starter sengaja menulis konten generik). Lokasi perubahan: `ar_app/make_temple_glb.py` (daftar `HOTSPOTS`, **tetap sumber tunggal** agar `position/normal` tak drift terhadap GLB) lalu regenerasi `hotspots.json`; jika menambah bagian geometri baru, ubah `PARTS` + hotspot dalam fungsi/skrip yang sama; verifikasi bbox dan posisi hotspot berada pada permukaan/dekat bagian terkait. Jika (a): pastikan GLB berlisensi jelas; skala dalam **meter**; periksa ukuran file/jumlah poligon ramah GPU ponsel; ganti `src`/`alt`; atur ulang `camera-orbit`; hotspot baru ditulis ulang untuk koordinat model itu; catat lisensi, sumber, penulis, URL, tanggal unduh di README. **Pertahankan** fitur bawaan (kuis, toggle bahasa) dan perbaiki D3 bila disetujui.

**3-2 (G4, prediksi oklusi).** Prosedur ketat:
1. Berdasarkan geometri model dan `camera-orbit` default, **tulis prediksi di `laporan/prediksi_oklusi.md` dan buat commit Git tersendiri sebelum menjalankan uji oklusi** (pesan commit mis. `docs: prediksi oklusi hotspot (sebelum uji)`; hash commit dicatat di laporan sebagai bukti urutan waktu). Prediksi memuat: hotspot yang diperkirakan paling sulit, sudut/kondisi, dan alasan geometris. Tandai `⚠ KONFIRMASI PENGGUNA` — pengguna boleh menyunting sebelum commit.
2. Baca dokumentasi `<model-viewer>` tentang `data-visible` (lihat D4), lalu uji: putar kamera (atau gunakan `camera-orbit`/`cameraOrbit` via skrip/DevTools) dan amati atribut `data-visible` serta tampilan; boleh menambah skrip Playwright untuk mencuplik status `data-visible` per hotspot pada sejumlah sudut (hasil nyata ke `evidence/lab3/occlusion_test.txt`). Pengguna mengambil screenshot (L3-05…).
3. **Rekonsiliasi:** bandingkan prediksi vs hasil; jelaskan bila meleset. Jangan menulis ulang prediksi setelah melihat hasil.

**3-3 (G6, publikasi).** Agent menyiapkan: (i) `README.md` bagian "Deploy"; (ii) berkas workflow GitHub Actions `/.github/workflows/pages.yml` yang mengunggah folder `ar_app/` sebagai artefak Pages (lihat D15; verifikasi sintaks aksi resmi di dokumentasi GitHub terbaru — **tidak dari ingatan**); (iii) daftar langkah untuk pengguna: buat repo, push, Settings → Pages → Source: GitHub Actions, tunggu deploy, catat URL `https://<user>.github.io/<repo>/`. Agent **tidak** melakukan push/aktivasi. Setelah URL diberikan pengguna, agent boleh mem-*fetch* URL bila memungkinkan untuk memeriksa respons 200 dan keberadaan `index.html`/`assets/` (catat hasil nyata; bila tak bisa mengakses, tulis keterbatasan).

**3-4 (clean clone + Verified; G7).** Agent menyiapkan skrip/instruksi `reproduce_from_clean.md` dan menjalankan urutan di direktori sementara (mis. `git clone` repo lokal ke `/tmp/clean`): `pip install -r requirements.txt` → `python tests.py` (hijau) → `cd ar_app && python make_temple_glb.py` → `python -m http.server 8743` (cek HTTP 200 untuk `index.html`, `assets/pusaka_temple.glb`, `assets/hotspots.json`) → (bila Playwright & internet tersedia) `python verify_ar_app.py`. Simpan transkrip utuh di `evidence/lab3/clean_clone_transcript.txt`. Baris **Verified** (tabel di README) berisi: item, status, tanggal, toolchain, **perangkat fisik + browser** — bagian perangkat **diisi pengguna** (G7); sebelum itu tulis `BELUM DIUJI — menunggu pengguna`.

**3-5 (integrasi, 1 paragraf).** Kerangka isi wajib (kerjakan dengan analisis nyata): *berubah* — format ekspor ke `.glb` (glTF 2.0; dari OBJ/MTL/rig Modul 3–4), tekstur (embed di GLB; ukuran/kompresi), **skala ke meter** (model Modul 3/4 memakai "world units"; terapkan faktor skala saat ekspor atau `scale` pada `<model-viewer>`), pivot/origin dan arah atas (+y) agar duduk di lantai, **posisi/normal hotspot** (dihitung ulang pada koordinat model baru), animasi (atribut `animation-name`/`autoplay` bila scene rigged/animasi `[LUAR-PDF]` — verifikasi dokumentasi), batas poligon/ukuran untuk GPU ponsel; *tidak berubah* — shell HTML/JS (`index.html`, `app.js`, `style.css`), logika injeksi hotspot dari JSON, panel info, bahasa, kuis, pola deploy HTTPS. Pastikan paragraf menyebut Modul 3 **atau** Modul 4 secara spesifik sesuai pilihan pengguna; tanyakan bila belum jelas.

**3-6 (refleksi ½ halaman).** Draf berdasar pengalaman nyata pada proyek (apa yang `model-viewer` mengurus: sesi AR, handoff Scene Viewer/Quick Look/WebXR, rendering/orbit/oklusi hotspot; apa yang tetap tanggung jawab sendiri: konten & sumber, skala meter, provenance/lisensi, penempatan hotspot, HTTPS, performa model). ⚠ KONFIRMASI PENGGUNA.

---

### 8E. Optional Extension Labs `[PDF h.26]` — hanya bacaan/eksplorasi, **tidak dinilai**

- **Run the real pipeline** — bila ada GPU CUDA: jalankan `ns-train nerfacto` atau Instant-NGP pada capture Lab 1; bandingkan kualitas render dan waktu latih dengan pipeline toy.
- **Trilinear interpolation** — baca cara NeRF/voxel-grid nyata menginterpolasi 8 voxel tetangga alih-alih nearest-neighbour; **sketsakan (jangan implementasikan)** bagaimana backward §10.4 harus mendistribusikan gradien sebuah sampel ke 8 voxel, bukan 1.
- **Gaussian Splatting** — baca ringkasan 3D Gaussian Splatting (2023) sebagai representasi alternatif lebih cepat dibanding medan implisit NeRF; catat **satu hal** yang direpresentasikan secara **eksplisit** yang tidak oleh NeRF.
- **iOS Quick Look / USDZ** — baca dokumentasi USDZ Apple; coba konversi `pusaka_temple.glb` dengan konverter USDZ dan uji Quick Look di iPhone.

▶ Agent **tidak mengerjakan** opsional kecuali pengguna meminta; boleh menyiapkan catatan bacaan singkat bila diminta. Jangan menaruhnya dalam rubrik.

---

### 8F. Analysis Assignment `[PDF h.27–28]`

**Ketentuan:** analisis dan pertahankan pekerjaan Lab. Gunakan keluaran Lab 1–3. Kirim laporan terstruktur dan **siap menjalankan `python tests.py`** serta **menelusuri satu commit** dalam sidang lisan singkat (viva).

**A1. Dari Lab 1 — capture sendiri dan tool nyata.**
- Capture Anda (foto sendiri atau fallback terdokumentasi), perhitungan ray pinhole manual untuk satu piksel, dan keluaran `ray_generator.py` yang sesuai.
- Reproduksi hasil tool dengan tangan: arah ray untuk satu piksel pilihan Anda, **dengan ≥ 3 desimal**.

**A2. Dari Lab 2 — renderer dari nol dan gradiennya.**
- Contoh E1–E2 direproduksi oleh `tests.py` (angkanya, bukan "passed"): ray **(0.625, 0, −0.781)**; bobot compositing **(0.5, 0.25, 0.25)**.
- Ketidakcocokan terburuk pemeriksaan finite-difference Anda, dan hasil pemeriksaan "break it on purpose" (apa yang gagal, dan mengapa itu membuktikan tes punya gigi).
- Bentuk adegan tambahan Anda dan capture/rekonstruksi 8-view-nya.

**A3. Dari Lab 2 — diagnose and fix, dengan bukti.**
- Penalaran pra-perbaikan Anda (mengapa PSNR view latih saja bukan bukti cukup), angka PSNR novel-view buggy vs fixed, dan perbaikan **≥ 1** yang diterapkan dan diukur. Kaitkan dengan pitfall §12.

**A4. Dari Lab 3 — AR app dan keputusan.**
- Konfirmasi bahwa `verify_ar_app.py` (atau pengujian manual jika Playwright tidak tersedia) lulus terhadap versi app Anda, dan hasil uji **perangkat nyata** (perangkat + browser + apa yang terlihat).
- Prediksi oklusi hotspot Anda, ujinya, dan rekonsiliasinya.
- **Pernyataan keterbatasan: ≥ 2 kondisi konkret** di mana AR app ini perlu diubah (model terlalu besar/kompleks untuk GPU ponsel; bagian yang harus terlihat dari **dalam** model; pengguna di browser tanpa dukungan WebXR), **satu baris** masing-masing.
- Jawaban integrasi satu paragraf Anda (bagaimana aset Modul 3/4 masuk ke halaman yang sama).

**A5. Reproducibility & viva.**
- Transkrip clean-clone: `pip install` → `make_temple_glb` → `tests.py` hijau; **URL AR app yang di-hosting**.
- Bersiaplah untuk: menjalankan `tests.py` secara langsung; membuka AR app dan memicu AR di ponsel nyata; menelusuri **satu commit** dan menjawab *"mengapa fungsi aktivasi ini di sini?"* serta *"apa yang terjadi jika model ini punya lubang yang dapat dilewati ray sampai tembus?"*.

**Struktur laporan (wajib urut)** `[PDF h.28]`: **Capture & ray manual Anda → Renderer dari nol, verifikasi gradien, dan ekstensi scene Anda → Diagnose-and-fix (bukti, perbaikan, pembuktian) → AR app, keputusan oklusi, dan integrasi → Limitations → Reproducibility (transkrip clean-clone + URL AR app + uji perangkat).**

▶ **Panduan agent:**
- **A2 gigi tes:** jelaskan secara konkret: tanpa suku `suffix`, gradien mengabaikan bahwa menaikkan α sampel dekat menghalangi sampel jauh sehingga galat besar (laporkan angka nyata); itu membuktikan tes akan menangkap kesalahan turunan sungguhan.
- **A4 limitations (≥2, satu baris tiap kondisi):** contoh kandidat — (1) model >puluhan MB / jutaan segitiga ⇒ lambat/gagal di GPU ponsel ⇒ perlu dekimasi/kompresi/LOD; (2) hotspot di dalam bilik/lorong yang tak terlihat dari luar ⇒ perlu mode potong/bagian dalam atau kamera di dalam; (3) browser tanpa WebXR/iOS tanpa USDZ ⇒ fallback Quick Look/USDZ atau tampilan 3D biasa; (4) tanpa HTTPS ⇒ AR tidak aktif; (5) CDN model-viewer tak terjangkau ⇒ app tak termuat (D9). Pilih yang nyata bagi proyek pengguna.
- **A5 viva — jawaban kunci untuk `viva_notes.md`:**
  - *Mengapa softplus untuk σ dan sigmoid untuk c?* σ harus ≥ 0 (σ negatif ⇒ α negatif, transmittance membesar, tidak fisis) dan c ∈ [0,1] (warna valid); keduanya diferensiabel sehingga gradien mengalir; turunannya sederhana (softplus′ = sigmoid; sigmoid′ = s(1−s)); titik awal σ_raw=0 menghindari gradien teredam (pitfall).
  - *Jika model punya lubang yang dapat ditembus ray?* Sepanjang ray semua sampel berdensitas ~0 ⇒ α≈0 ⇒ T tetap 1 ⇒ semua bobot ≈ 0 ⇒ piksel = warna latar (suku `T_N·c_bg`; di toy putih; di AR itu menjadi tampak dunia nyata/latar). Tidak ada kasus khusus; "tidak kena apa-apa" adalah σ rendah. Konsekuensi pembelajaran: voxel di sepanjang ray yang menembus tidak menerima gradien bermakna dari piksel itu; dalam hotspot/AR, bagian dalam yang terlihat melalui lubang perlu geometri/konten di sana; untuk rekonstruksi, area tak teramati (tak ada view) tak terdefinisi (kaitkan ke view coverage).
  - *Mengapa `reverse cumsum`?* menghitung "jumlah semua di belakang sampel k" untuk semua k dalam satu lintasan vektor, bukan loop per sampel (kompleksitas O(N) per ray).
  - *Mengapa tes finite-difference memakai selisih tengah?* galat O(ε²) vs O(ε) pada selisih maju.
  - *Mengapa novel view 190°?* jauh dari klaster [0,20] sehingga menguji generalisasi sejati; 22.5° hanya 2.5° dari view 20° (interpolasi mudah) — lihat README.
  - *Apa yang diubah di commit X dan mengapa?* ringkas dari `decision_log.md`.

**Penilaian** `[PDF h.28]`: lihat Bagian 3.3. Catatan penting dari PDF: pengumpulan yang tidak dapat dibedakan dari starter asli atau dari penyelesaian LLM langsung mendapat **nol** pada baris "pemahaman & pipeline" dan "aplikasi AR / integrasi" — lihat Bagian 1.3.

---

## 9. Workflow Pengerjaan Bertahap (7 Fase)

Urutan fase mengikuti struktur Modul 5 (Prelim → Lab 1–3 → Analysis). **Di akhir tiap fase**, agent melapor singkat ke pengguna: apa yang selesai, bukti yang tersimpan, dan **gerbang [PENGGUNA] yang menunggu** (Bagian 2). Kerjakan bagian yang tidak terblokir sambil menunggu gerbang. **Commit Git setelah tiap langkah bermakna** (pesan jelas; mis. `feat(lab2): add own scene shape to scene_density_color`), dan perbarui `changelog.md`/`decision_log.md` **pada saat itu**.

### Fase 1 — Project Audit & Planning

1. Tentukan `PROJECT_ROOT` (folder berisi `nerf_toy.py`). Jika belum ada `.git/`, jalankan `git init` dan buat **commit baseline** "chore: import starter Module5 (unmodified)" **sebelum mengubah apa pun** (penting untuk viva: membedakan starter vs perubahan pengguna).
2. Buat kerangka: `laporan/`, `evidence/{baseline,prelim,lab1,lab2,lab3}/`, `decision_log.md`, `changelog.md`, `viva_notes.md` (kosong dengan judul).
3. Pasang dependency: `python -m pip install -r requirements.txt` (opsional Playwright: `pip install playwright && python -m playwright install chromium`).
4. **Baseline sebelum perubahan** (simpan transkrip utuh ke `evidence/baseline/*.txt`, beserta versi Python/NumPy/OS dan `date`): `python ray_generator.py`, `python volume_render.py`, `python capture.py`, `python fit_nerf_toy.py`, `python nerf_bug.py`, `python tests.py`; lalu `cd ar_app && python make_temple_glb.py` (periksa `git diff` pada asset: harus tidak berubah selain akhir baris), serve `python -m http.server 8743`, dan (bila internet + Playwright ada) `python verify_ar_app.py` — **catat hasil nyata, termasuk kegagalan**. Jangan menulis angka audit di Bagian 4.3 sebagai hasil Anda.
5. Verifikasi D3 dan D4 secara empiris di browser (atau via Playwright): apakah panel terbuka berganti bahasa tanpa klik ulang? apa yang dilakukan atribut `data-visible` pada hotspot di versi model-viewer 3.5.0?
6. Tanyakan gerbang awal: **G1, G2, G5, G9, G10** (dan G3 bila capture/ponsel sudah ada).
7. Salin temuan D1–D16 ke `decision_log.md` sebagai entri awal (konteks, alternatif, keputusan).
8. Susun rencana singkat (≤ 1 halaman) di `decision_log.md`: urutan kerja, risiko, file yang akan diubah.

**DoD Fase 1:** baseline tersimpan; commit baseline ada; kerangka dokumentasi ada; D3/D4 diverifikasi atau ditandai belum teruji; gerbang awal sudah ditanyakan.

### Fase 2 — Preliminary Study

Kerjakan **seluruh** Q1–Q5 beserta subpertanyaan (Bagian 8A) di `laporan/01_preliminary_study.md`.
- **Urutan wajib untuk Q3(c):** tulis jawaban metode finite difference **sebelum** membaca isi `tests.py` secara rinci (jika sudah terbaca saat audit, jelaskan dengan kata sendiri tanpa menyalin).
- Verifikasi hitungan manual Q1(b) dan Q2(c) dengan menjalankan skrip, tetapi tampilkan langkah manualnya.
- Riset Q4 dengan sumber nyata (Bagian 8A langkah 5).
- Sisipkan placeholder P-01…P-03 bila ingin diagram gambar; diagram ASCII tetap wajib minimal satu (ray) dan satu (compositing).
- Tambahkan Daftar Pustaka.

**DoD Fase 2:** semua 14 butir (Q1a,b,c; Q2a,b,c; Q3a,b,c; Q4a,b,c,d; Q5) terjawab; hitungan manual benar; ≥ 4 halaman setara 1.5 spasi; sumber Q4 nyata dengan tanggal; commit.

### Fase 3 — Lab Implementation

**3.1 Lab 1** (Bagian 8B): toolchain; gerbang G2 (capture); baca nerfstudio; G3 → skrip `lab1_my_pixel_ray.py`; refleksi insiden; baris provenance; (opsional) `check_provenance.py`.

**3.2 Lab 2** (Bagian 8C):
- Scene tambahan asli di `nerf_toy.py` (perubahan minimal), regenerasi capture, ulang fit/bug/tests (D12).
- `lab2_break_gradient.py` (tanpa merusak `nerf_toy.py`).
- Tambah `sigma_init` ke `VoxelGrid` (default perilaku lama) + `lab2_sigma_init_sweep.py`; (opsional-pilihan) `lab2_third_view.py`.
- Tambahkan ke `tests.py` pemeriksaan baru yang bermakna (mis. `VoxelGrid(sigma_init=0)` identik perilaku lama; bentuk baru berada di dalam [−1,1]³; skrip break-it benar-benar gagal) dan **perbarui hitungan "N ok"** di README. Jangan menurunkan/menghapus pemeriksaan bawaan.

**3.3 Lab 3** (Bagian 8D):
- Konten/model sendiri (G5) via `make_temple_glb.py` sebagai sumber tunggal; regenerasi `assets/`.
- Perbaikan D3 (toggle bahasa memperbarui panel terbuka) dan, bila perlu, D4 (CSS `data-visible`); bersihkan kode mati `label`; ubah `verify_ar_app.py` agar menguji perilaku baru dan menyimpan screenshot otomatis **ke folder bukti tanpa menimpa** (atau jangan menyimpan screenshot sama sekali — pengguna yang mengambil).
- Update footer `index.html` agar provenance akurat (D10).
- Siapkan deploy (workflow Pages + README "Deploy") — G6.

**DoD Fase 3:** semua kode berjalan; `python tests.py` hijau (angka baru tercatat); tidak ada fitur bawaan yang hilang tanpa alasan; setiap perubahan punya entri changelog + decision_log.

### Fase 4 — Experiment & Validation

1. Jalankan ulang seluruh skrip pasca-perubahan; simpan transkrip di `evidence/lab2/` dan `evidence/lab3/` (nama jelas, bertanggal).
2. Jalankan sweep `sigma_init` (dan view ke-3 bila dipilih); simpan tabel angka.
3. **Prediksi oklusi** — sudah di-commit lebih dulu (Bagian 8D 3-2) — baru uji; catat hasil nyata.
4. Jalankan `verify_ar_app.py` (atau uji manual terdokumentasi bila Playwright/internet tak tersedia).
5. **Clean-clone** di direktori sementara (Bagian 8D 3-4) dan simpan transkripnya.
6. Catat **kegagalan/ketidakberhasilan** apa adanya (mis. exception, hasil yang tak sesuai harapan) dan bagaimana diselesaikan.
7. Minta pengguna: uji perangkat fisik (G7), screenshot (G8), publikasi URL (G6).

**DoD Fase 4:** semua angka yang akan dipakai laporan ada di `evidence/` bersama transkrip; hasil prediksi vs uji tercatat; item menunggu pengguna terdaftar.

### Fase 5 — Analysis Assignment

Jawab A1–A5 (Bagian 8F) berdasarkan teori **dan** bukti implementasi. **Jangan menyimpulkan** sesuatu yang tak didukung data (mis. jangan menyatakan "pasti karena X" bila hanya satu run; sebutkan bahwa seed & skala toy terbatas). Tulis ≥ 2 limitations. Persiapkan `viva_notes.md`: (i) peta commit penting dengan alasannya; (ii) jawaban pertanyaan viva (Bagian 8F); (iii) cara menjalankan `tests.py` live & menjelaskan setiap pemeriksaan; (iv) skrip demonstrasi singkat (urutan perintah) dan skenario kegagalan umum (CORS `file://`, HTTPS, CDN).

**DoD Fase 5:** A1–A5 lengkap; setiap klaim berangka merujuk file bukti; draf pribadi ditandai ⚠.

### Fase 6 — Documentation & Report

1. `README.md` diperbarui (Bagian 10.1) — hanya merujuk file yang nyata, memuat provenance, "Verified", deviasi.
2. Susun `laporan/02_laporan_analisis.md` mengikuti struktur Bagian 11, dengan placeholder gambar (Bagian 12) — **tanpa gambar aktual**.
3. Pastikan kedua laporan konsisten dengan kode & angka bukti (cek silang).
4. Tampilkan daftar **tugas manual pengguna** (screenshot, uji perangkat, URL, penyuntingan teks ⚠, ekspor Word).

**DoD Fase 6:** laporan lengkap & konsisten; semua placeholder terdaftar di Bagian 12 dengan nama file yang benar; README akurat.

### Fase 7 — Final Verification

1. Audit ulang terhadap *traceability matrix* (Bagian 13.2): setiap soal/subsoal ✔ dengan lokasi jawaban + bukti.
2. Jalankan `python tests.py` baru dan salin hasil ke `evidence/final/tests.txt`.
3. Clean-clone ulang; `git status` bersih; `.gitignore` tidak menyembunyikan bukti penting (ingat `out/` di-ignore: bila PPM `out/` dibutuhkan sebagai bukti, salin ke `evidence/`).
4. Periksa ejaan nama file placeholder, konsistensi angka antar bagian, tidak ada klaim yang belum dijalankan, tidak ada `TODO` tersisa selain gerbang pengguna.
5. Serahkan ringkasan akhir: apa yang selesai, apa yang menunggu pengguna (daftar), keterbatasan environment, dan langkah manual.

---

## 10. Dokumentasi Pengembangan (wajib, diperbarui selama proses)

### 10.1 `README.md`

Perbarui README starter (jangan menimpa informasi benar; hapus rujukan ke file yang tidak ada — D6/D8). Isi minimal: tujuan & konteks Modul 5; teknologi (Python, NumPy, pygltflib, `<model-viewer>` 3.5.0, opsional Playwright); **struktur direktori nyata**; dependency & instalasi; cara menjalankan **tiap skrip** (tabel "satu perintah per tugas": `python ray_generator.py`, `python volume_render.py`, `python capture.py`, `python fit_nerf_toy.py`, `python nerf_bug.py`, `python tests.py`, `cd ar_app && python make_temple_glb.py`, `python -m http.server 8743`, `python verify_ar_app.py`, plus skrip baru); cara pengujian; **Provenance & lisensi aset** (Bagian 14.3); "Verified" (item, status, tanggal, toolchain, **perangkat fisik**); *Known deviations* (capture sintetis vs nyata; nearest-voxel; GPU/COLMAP tidak dipakai; USDZ/AR perangkat bila belum diuji); URL AR app hasil deploy; daftar perubahan asli vs starter (ringkas, rujuk `changelog.md`).

### 10.2 `decision_log.md`

Format per entri:

```
## DL-00N — <judul keputusan>  (<tanggal>)
- Konteks/masalah:
- Alternatif yang dipertimbangkan:
- Keputusan & alasan:
- Konsekuensi/dampak (kode, hasil, laporan):
- Referensi butir PDF / temuan (Dxx):
```
Entri awal wajib: D1–D16 (Bagian 5), keputusan format laporan (Bagian 11.1), pilihan Lab 3.1, definisi "intermediate" untuk view ke-3, pilihan sudut/ukuran bentuk scene baru, keputusan `sigma_init` default, keputusan deploy.

### 10.3 `changelog.md`

Kronologis, per tanggal/tahap: file dibuat; file dimodifikasi (apa & mengapa); fitur ditambah; bug diperbaiki; pengujian yang dijalankan (+ hasil nyata); status tiap fase (Fase 1…7). Perbarui **segera setelah** tiap perubahan.

### 10.4 Disiplin Git

Commit baseline starter lebih dulu; commit kecil per perubahan; pesan menjelaskan *mengapa*; **commit prediksi oklusi terpisah dan sebelum uji**; jangan *squash* sehingga viva dapat menelusuri satu commit; jangan menyimpan kredensial/token; jangan `push` tanpa instruksi pengguna.

---

## 11. Struktur dan Format Laporan Akhir

### 11.1 Jumlah dan nama dokumen `[KEPUTUSAN]`

PDF tidak menyebut nama file laporan maupun apakah Lab dilaporkan terpisah. Dari teks: Preliminary Study **dikirim sebelum lab** `[PDF h.9]`; Analysis Assignment adalah **satu laporan terstruktur** yang memakai output Lab 1–3 `[PDF h.27–28]`. Maka disusun **dua dokumen** (catat di decision_log; konfirmasi G10 dengan pengguna bila format penyerahan berbeda):

1. `laporan/01_preliminary_study.md` — Q1–Q5 (Bagian 8A).
2. `laporan/02_laporan_analisis.md` — memuat hasil Lab 1–3 dan A1–A5 sesuai struktur wajib PDF.

### 11.2 Kerangka `02_laporan_analisis.md` (urutan wajib PDF)

```
# Laporan Analisis Modul 5 — <judul> (nama, NIM [diisi pengguna], tanggal)
0. Ringkasan & lingkup (toolchain Lab 1.1; pernyataan jujur tentang fallback/capture sendiri)
1. Capture & ray manual Anda                                   ← Lab 1.1–1.4, A1
   1.1 Capture (foto sendiri / fallback + pernyataan)
   1.2 Bacaan nerfstudio (½ halaman)
   1.3 Perhitungan ray manual satu piksel (≥ 3 desimal) vs ray_generator.py
   1.4 Refleksi kasus ArtStation (2022) & Nefertiti (2016); baris provenance; cek otomatis
2. Renderer dari nol, verifikasi gradien, ekstensi scene       ← Lab 2.1–2.2, A2
   2.1 E1–E2 (angka), 2.2 Scene tambahan + capture 8 view + hasil fit
   2.3 Finite-difference: galat terburuk; Break-it-on-purpose
3. Diagnose-and-fix (bukti, perbaikan, pembuktian)             ← Lab 2.3–2.4, A3
   3.1 Penalaran pra-perbaikan, 3.2 Buggy vs fixed (angka), 3.3 Perbaikan ≥1 (+ tabel), 3.4 Kaitan pitfall §12
4. AR app, keputusan oklusi, dan integrasi                     ← Lab 3.1–3.2, 3.5–3.6, A4
   4.1 Model/konten & provenance, 4.2 Prediksi → uji → rekonsiliasi, 4.3 Verifikasi (verify/manual + perangkat)
   4.4 Integrasi M3/M4 (1 paragraf), 4.5 Refleksi (½ halaman)
5. Limitations (≥ 2, satu baris tiap kondisi)
6. Reproducibility (transkrip clean-clone + URL AR app + uji perangkat)  ← Lab 3.3–3.4, A5
7. Daftar Pustaka
Lampiran: tabel traceability; daftar placeholder gambar
```

### 11.3 Aturan format (agar mudah diekspor ke Word)

- Markdown rapi; heading konsisten (`#`, `##`, `###`); penomoran mengikuti PDF (Q1.(a), Lab 2.3, A4, dst.).
- Rumus **LaTeX** (`$...$` inline, `$$...$$` display), mis. $\alpha_i = 1 - e^{-\sigma_i \delta_i}$.
- Tabel Markdown sederhana (hindari sel sangat panjang/bersarang agar aman diekspor).
- Potongan kode **pendek** dengan penjelasan di bawahnya; kutip nama file & fungsi; jangan menempel seluruh file.
- Hasil & analisis hanya berdasarkan **hasil aktual**; angka merujuk `evidence/…`.
- Diagram teks ASCII di blok kode boleh; gambar aktual → placeholder.
- Ekspor Word (contoh, `[LUAR-PDF]`, verifikasi `pandoc --version` dulu): `pandoc laporan/02_laporan_analisis.md -o laporan/02_laporan_analisis.docx` (rumus LaTeX dikonversi ke persamaan Word). Atur spasi 1.5 & jumlah halaman Preliminary Study **di Word oleh pengguna**. Bila pandoc tidak ada, beri tahu pengguna cara mengimpor Markdown ke Word.

---

## 12. Registri Placeholder Gambar (pengguna mengambil gambar manual)

**Agent tidak membuat, merender, atau menyisipkan gambar aktual.** Folder `evidence/…` hanya berisi transkrip teks dari agent (`.txt`/`.csv`) dan, kelak, gambar milik pengguna.

### 12.1 Format blok placeholder di laporan

```
[PLACEHOLDER GAMBAR <ID>: <apa yang harus terlihat, spesifik>]
- Nama file: <nama>.png
- Lokasi: evidence/<lab>/<nama>.png
- Caption: Gambar {N}. <keterangan>
- Posisi: <tepatnya di bagian laporan mana>
- Kondisi screenshot: <jendela, pengaturan, hal yang wajib terlihat>
```
`{N}` = nomor urut gambar menurut urutan kemunculan di dokumen (agent menetapkan, konsisten dengan ID). Jika program belum dijalankan oleh agent, jangan menyuruh pengguna mengambil screenshot sesuatu yang belum terbukti jalan.

### 12.2 Daftar placeholder (nama, lokasi, posisi, dan kondisi disesuaikan Modul 5)

**Preliminary Study** (opsional diagram bergambar; diagram ASCII tetap wajib):

| ID | Yang harus terlihat | File → lokasi | Posisi di laporan | Caption |
|---|---|---|---|---|
| P-01 | Sketsa pinhole terbalik: pusat kamera, bidang citra, piksel (u,v), ray `o+t·d`, sumbu x kanan/y atas/−z depan, dengan nilai contoh f=100, (400,240) | `prelim_ray_diagram.png` → `evidence/prelim/` | Setelah jawaban Q1(b) | Gambar {N}. Pembangkitan ray dari piksel (pinhole terbalik). |
| P-02 | Ray dengan 3 sampel (merah, hijau, biru), nilai α, T_i, dan bobot 0.5/0.25/0.25 | `prelim_compositing_diagram.png` → `evidence/prelim/` | Setelah Q2(c) | Gambar {N}. Compositing tiga sampel front-to-back. |
| P-03 | Diagram alur forward → loss → backward → pembanding finite-difference | `prelim_gradcheck_flow.png` → `evidence/prelim/` | Setelah Q3(c) | Gambar {N}. Alur verifikasi gradien dengan finite difference. |

**Lab 1:**

| ID | Yang harus terlihat | File → lokasi | Posisi | Caption |
|---|---|---|---|---|
| L1-01 | *(jika foto sendiri)* contact sheet 15–30 foto yang memperlihatkan **sebaran sudut** di sekitar objek (urut sesuai posisi berjalan) | `lab1_capture_contact_sheet.png` → `evidence/lab1/` | §1.1 setelah deskripsi capture | Gambar {N}. Capture sendiri: sebaran sudut pengambilan. |
| L1-02 | *(jika fallback)* terminal menampilkan `python capture.py` (8 baris view/angle) + salah satu `view_*.ppm` yang dibuka & diperbesar (citra 20×16 px) | `lab1_fallback_capture.png` → `evidence/lab1/` | §1.1, di samping pernyataan fallback | Gambar {N}. Fallback: capture sintetis 8-view ring. |
| L1-03 | Foto hitungan tangan untuk piksel pilihan: f_px, (cx,cy), (u,v), langkah hingga arah ray | `lab1_my_pixel_manual.png` → `evidence/lab1/` | §1.3 | Gambar {N}. Perhitungan manual ray untuk piksel (u,v). |
| L1-04 | Terminal: keluaran `lab1_my_pixel_ray.py` dan `ray_generator.py` dengan nilai ≥ 3 desimal yang cocok dengan L1-03 | `lab1_my_pixel_terminal.png` → `evidence/lab1/` | §1.3 setelah L1-03 | Gambar {N}. Konfirmasi komputasi ray piksel pilihan. |
| L1-05 | *(opsional)* halaman dokumentasi nerfstudio yang dibaca (judul + bagian model kamera) dengan URL terlihat | `lab1_nerfstudio_doc.png` → `evidence/lab1/` | §1.2 | Gambar {N}. Halaman dokumentasi nerfstudio yang dirujuk. |

**Lab 2:**

| ID | Yang harus terlihat | File → lokasi | Posisi | Caption |
|---|---|---|---|---|
| L2-01 | Terminal: `ray_generator.py` + `volume_render.py` (ray (0.625,0,−0.781); bobot 0.500/0.250/0.250; jumlah 1.000; warna (0.500,0.250,0.250)) | `lab2_e1_e2_terminal.png` → `evidence/lab2/` | §2.1 | Gambar {N}. Reproduksi Contoh E1–E2. |
| L2-02 | Terminal: `python tests.py` penuh sampai "ALL CHECKS PASSED (N ok)" **dan** baris `max|err|` finite-difference terlihat | `lab2_tests_green.png` → `evidence/lab2/` | §2.3 | Gambar {N}. Hasil `tests.py` termasuk galat gradien terburuk. |
| L2-03 | Terminal: skrip *break-it-on-purpose* gagal dengan `max|err|` besar (jelas berbeda dari ~1e−11) | `lab2_break_gradient_fail.png` → `evidence/lab2/` | §2.3 setelah L2-02 | Gambar {N}. Pemeriksaan gagal ketika suku suffix dibuang. |
| L2-04 | Contact sheet 8 view capture scene **dengan bentuk tambahan Anda** (buka `data/pusaka_capture/view_*.ppm`; perbesar), urut 0°…315° | `lab2_own_shape_views.png` → `evidence/lab2/` | §2.2 | Gambar {N}. Capture 8-view untuk scene dengan bentuk tambahan. |
| L2-05 | Berdampingan `out/novel_view_target.ppm`, `novel_view_predicted.ppm`, `novel_view_diff_x4.ppm` (label ketiganya) | `lab2_fit_novel_comparison.png` → `evidence/lab2/` | §2.2 setelah angka PSNR | Gambar {N}. Novel view: target vs prediksi vs selisih ×4. |
| L2-06 | Terminal: `python nerf_bug.py` penuh (BUGGY & FIXED, PSNR train/novel, selisih) | `lab2_nerf_bug_terminal.png` → `evidence/lab2/` | §3.2 | Gambar {N}. Keluaran diagnose-and-fix. |
| L2-07 | Berdampingan `out/bug_novel_target.ppm`, `bug_novel_buggy.ppm`, `bug_novel_fixed.ppm` pada novel 190° (label) | `lab2_bug_novel_comparison.png` → `evidence/lab2/` | §3.2 | Gambar {N}. Novel 190°: target, model 2-view, model 8-view. |
| L2-08 | Plot kurva MSE latih vs iterasi untuk tiap `sigma_init` (legenda jelas); **dibuat pengguna** dengan opsi `--save` pada skrip sweep | `lab2_sigma_init_mse_curves.png` → `evidence/lab2/` | §3.3 setelah tabel angka | Gambar {N}. Kecepatan penurunan MSE untuk berbagai init `sigma_raw`. |
| L2-09 | *(jika opsi B)* terminal/tabel sapuan sudut view ke-3 dan PSNR novel | `lab2_third_view_terminal.png` → `evidence/lab2/` | §3.3 | Gambar {N}. Pemulihan PSNR novel dengan view ke-3. |

**Lab 3:**

| ID | Yang harus terlihat | File → lokasi | Posisi | Caption |
|---|---|---|---|---|
| L3-01 | Browser desktop di `http://localhost:8743/index.html`: model dengan **semua hotspot** terlihat; URL terlihat | `lab3_ar_overview.png` → `evidence/lab3/` | §4.1 | Gambar {N}. Tampilan awal Pusaka3D AR Explainer. |
| L3-02 | Panel info terbuka (bahasa EN) setelah mengetuk satu hotspot milik Anda | `lab3_infopanel_en.png` → `evidence/lab3/` | §4.1 | Gambar {N}. Panel info berbahasa Inggris. |
| L3-03 | Panel yang sama setelah toggle bahasa ke ID (tanpa mengetuk ulang bila D3 diperbaiki) | `lab3_infopanel_id.png` → `evidence/lab3/` | §4.1 | Gambar {N}. Panel info berbahasa Indonesia. |
| L3-04 | Mode kuis aktif: banner "Tap the part named: …" dan skor | `lab3_quizmode.png` → `evidence/lab3/` | §4.1 | Gambar {N}. Mode kuis. |
| L3-05 | **Pasangan** gambar dari dua sudut kamera: hotspot yang Anda prediksi sulit-di-occlude terlihat dari satu sudut dan tertutup/ditandai tersembunyi dari sudut lain | `lab3_occlusion_pair.png` → `evidence/lab3/` | §4.2 setelah rekonsiliasi | Gambar {N}. Uji oklusi hotspot dari dua sudut. |
| L3-06 | *(opsional)* DevTools memperlihatkan atribut `data-visible` pada elemen hotspot saat terlihat vs tersembunyi | `lab3_data_visible_devtools.png` → `evidence/lab3/` | §4.2 | Gambar {N}. Status `data-visible` hotspot. |
| L3-07 | Layar ponsel nyata dalam sesi AR: model **menempel pada permukaan nyata** (lantai/meja); tampak browser/launcher AR | `lab3_phone_ar_session.png` → `evidence/lab3/` | §4.3 / §6 | Gambar {N}. Sesi AR pada perangkat fisik ({perangkat}, {browser}). |
| L3-08 | Sesi AR dengan **benda pembanding skala** (penggaris/botol/telapak tangan) di samping model untuk menunjukkan ukuran nyata (tinggi model terukur 0.42 m bila model asli dipertahankan) | `lab3_phone_ar_scale.png` → `evidence/lab3/` | §4.3 | Gambar {N}. Pemeriksaan skala dunia nyata. |
| L3-09 | Terminal `verify_ar_app.py` "ALL CHECKS PASSED (N ok)" **atau** bukti uji manual (checklist) | `lab3_verify_ar_app.png` → `evidence/lab3/` | §4.3 | Gambar {N}. Verifikasi otomatis AR app. |
| L3-10 | Browser membuka URL GitHub Pages **HTTPS** (gembok/URL terlihat) menampilkan app | `lab3_deployed_https.png` → `evidence/lab3/` | §6 | Gambar {N}. AR app terhosting pada HTTPS. |
| L3-11 | Terminal transkrip clean-clone: `pip install` → `python tests.py` hijau → `make_temple_glb.py` → server berjalan | `lab3_clean_clone.png` → `evidence/lab3/` | §6 | Gambar {N}. Reproduksi dari clone bersih. |

> Agent menambah/mengurangi ID bila implementasi berubah (mis. tidak memakai opsi B → hapus L2-09), tetapi **setiap gambar yang dirujuk laporan harus ada di registri ini** dan sebaliknya.

---

## 13. Quality Control, Larangan, dan Checklist

### 13.1 Larangan

- Jangan melewatkan soal/subsoal; jangan mengganti tujuan praktikum dengan proyek lain.
- Jangan membangun ulang proyek dari nol; jangan menghapus fitur bawaan tanpa alasan tercatat; jangan refactor besar tanpa alasan; jangan menambah fitur yang mengganggu tujuan utama.
- Jangan mengarang hasil eksperimen, pengukuran, screenshot, sumber, tanggal, atau hasil uji perangkat.
- Jangan mengklaim program berjalan jika belum dijalankan; jangan menyatakan "selesai" hanya karena ter-compile.
- Jangan menulis laporan yang tak sesuai implementasi aktual; jangan menyembunyikan keterbatasan atau kegagalan.
- Jangan membuat/menyisipkan gambar aktual; jangan memakai screenshot bawaan starter sebagai bukti pengguna.
- Jangan menimpa file bukti bawaan (`ar_app/screenshots/*`) tanpa mencatat.
- Jangan mengisi bagian [PENGGUNA] sebagai atas nama pengguna.
- Jangan mengubah ambang tes (`1e-6`, `> 1.0 dB`) atau `NOVEL_ANGLE_DEG` untuk "membuat tes lulus"; bila diubah, catat alasannya secara terbuka.
- Jangan menjalankan `push`/deploy tanpa instruksi pengguna.
- Perubahan "identitas pengembangan" harus nyata: bukan sekadar mengganti nama variabel/format; tiap modifikasi punya alasan dan kaitan ke butir PDF.

### 13.2 Traceability matrix (lengkapi di Fase 7: lokasi jawaban + bukti + ✔)

| ID PDF | Ringkas | Dijawab di | Bukti | ✔ |
|---|---|---|---|---|
| Q1.(a) | ray = inverse projection; arah bukan titik | 01 §Q1a | — | ☐ |
| Q1.(b) | (0.8, 0, −1) | 01 §Q1b | `ray_generator.py` | ☐ |
| Q1.(c) | negasi y | 01 §Q1c | — | ☐ |
| Q2.(a) | α, σ→0/∞ | 01 §Q2a | — | ☐ |
| Q2.(b) | T_i; T_iα_i | 01 §Q2b | — | ☐ |
| Q2.(c) | (0.5,0.25,0.25) | 01 §Q2c | `volume_render.py` | ☐ |
| Q3.(a) | differentiable → learn | 01 §Q3a | — | ☐ |
| Q3.(b) | softplus/sigmoid; σ<0 | 01 §Q3b | — | ☐ |
| Q3.(c) | finite difference (kata sendiri) | 01 §Q3c | — | ☐ |
| Q4.(a)–(d) | insiden, praktik, baris README, tanggal/sumber | 01 §Q4 | URL nyata | ☐ |
| Q5 | marker vs markerless; skala | 01 §Q5 | — | ☐ |
| Lab 1.1–1.5 | toolchain, capture, nerfstudio, ray ponsel, refleksi | 02 §1 | `evidence/lab1/` | ☐ |
| Lab 2.1 (E1–E2; scene baru) | | 02 §2 | `evidence/lab2/` | ☐ |
| Lab 2.2 (FD + break) | | 02 §2.3 | `evidence/lab2/` | ☐ |
| Lab 2.3 (diagnose) | | 02 §3 | `nerf_bug_output.txt` | ☐ |
| Lab 2.4 (≥1 perbaikan) | | 02 §3.3 | sweep CSV/TXT | ☐ |
| Lab 3.1–3.6 | model/konten, prediksi, deploy, clean-clone, integrasi, refleksi | 02 §4–6 | `evidence/lab3/` | ☐ |
| A1–A5 | analisis | 02 (struktur wajib) | semua | ☐ |
| Rubrik 5 kriteria | lihat 3.3 | — | — | ☐ |

### 13.3 Checklist akhir

☐ Semua soal & subsoal PDF terwakili · ☐ Semua batasan/parameter (mis. ≥ 3 desimal, ≥ 1 dB, ≥ 2 limitations, 5 hotspot baru jika opsi b, 15–30 foto) terpenuhi · ☐ Angka laporan = angka transkrip · ☐ `python tests.py` hijau di mesin pengguna · ☐ Clean-clone lulus · ☐ README, decision_log, changelog mutakhir · ☐ Provenance README = jawaban Lab 1.5(b) · ☐ Semua placeholder ada di registri · ☐ Tidak ada gambar aktual yang dihasilkan agent · ☐ Daftar tugas manual pengguna diserahkan · ☐ Keterbatasan environment dijelaskan.

### 13.4 Jika pengujian tidak dapat dilakukan agent

Tulis keterbatasannya secara eksplisit di laporan dan README, lalu berikan langkah manual untuk pengguna. Contoh: (i) tidak ada akses ke `cdn.jsdelivr.net` → `verify_ar_app.py` gagal pada "model reported loaded" (terjadi saat audit); langkah manual: jalankan di jaringan dengan internet, atau vendorkan `model-viewer`; (ii) tidak ada perangkat fisik → uji AR dilakukan pengguna (G7); (iii) tidak ada GPU/COLMAP → jalur nerfstudio tidak dijalankan (sesuai Lab 1.3 "Read, don't run"); (iv) tidak ada akses web → riset Q4/Lab 1.3 ditandai `[TIDAK-TERSEDIA]`.

---

## 14. Lampiran

### 14.1 Perintah cepat `[PDF h.18]` (jalankan dari `PROJECT_ROOT` kecuali dinyatakan)

| Tujuan | Perintah |
|---|---|
| Ray (E1) | `python ray_generator.py` |
| Compositing (E2) | `python volume_render.py` |
| Capture deterministik | `python capture.py` |
| Latih toy NeRF, lapor PSNR | `python fit_nerf_toy.py` |
| Diagnose-and-fix | `python nerf_bug.py` |
| Semua pemeriksaan | `python tests.py` |
| Bangun model & konten AR | `cd ar_app && python make_temple_glb.py` |
| Serve AR app | `cd ar_app && python -m http.server 8743` → `http://localhost:8743/index.html` |
| Cek AR app otomatis | `cd ar_app && python verify_ar_app.py [base_url]` |

### 14.2 Angka rujukan (BUKAN hasil Anda; hanya pembanding sanity-check)

E1 ray (0.800, 0, −1.000) / (0.625, 0, −0.781) · E2 bobot (0.5, 0.25, 0.25), warna (0.5, 0.25, 0.25) · `fit_nerf_toy.py`: train 20.69 dB, novel(22.5°) 14.44 dB · `nerf_bug.py`: buggy train 21.03 / novel 9.30 dB; fixed train 19.49 / novel 12.02 dB; +2.71 dB · `tests.py`: 17 ok, `max|err|` ≈ 4.66e−11 (PDF/README: ~3e−11) · GLB: 6 mesh, 6 material, tinggi 0.42 m.

### 14.3 Template provenance `README.md` (Q4(c), Lab 1.5(b))

```
## Provenance & License
- Asset: ar_app/assets/<nama>.glb
- Source / author: <URL atau "generated by ar_app/make_temple_glb.py (course starter, Module 5)">
- License: <CC0 / CC-BY 4.0 / ... atau "course material; license not specified by starter — TBD">
- AI-generated: <yes/no; tool + date + prompt jika yes>
- Captured-with / how made: <mis. procedural script; atau device + tanggal pemindaian>
- Content sources (hotspots): <URL + tanggal akses per klaim>
- Date recorded: <YYYY-MM-DD>
```
Cek otomatis yang diusulkan (Lab 1.5(c)): skrip/CI yang gagal bila README tidak memuat field `Source`, `License`, dan `Date recorded`.

### 14.4 Daftar yang **harus diverifikasi** sebelum dikutip (`[LUAR-PDF]`/`[TIDAK-TERSEDIA]`)

Rincian insiden ArtStation & Nefertiti (tanggal, isi kebijakan, praktik pasca-insiden) · isi dokumentasi nerfstudio "Camera Models/Nerfacto" · perilaku `data-visible` dan "occlusion culling" hotspot di `<model-viewer>` 3.5.0 · pembuatan USDZ otomatis untuk Quick Look · sintaks workflow GitHub Pages · rumus estimasi focal-length dari f35 · atribut animasi `<model-viewer>` untuk Modul 4 · tenggat pengumpulan · status lisensi aset starter · format penyerahan (Word/PDF, satu/dua dokumen).

### 14.5 Konteks industri (ringkasan Bagian 1.3–1.4 PDF `[PDF h.6–7]`)

Pinhole ray: ray tracer, NeRF, kalibrasi kamera (OpenCV intrinsics). Volume rendering: CT/MRI, VFX asap/api, NeRF (VTK, OpenVDB, renderer nerfstudio). Differentiable rendering: rekonstruksi 3D dari foto, inverse graphics (PyTorch3D, nerfstudio, Instant-NGP, Gaussian Splatting). NeRF: digital heritage, previz VFX, virtual production (nerfstudio, Instant-NGP, Luma AI, Polycam). Aset 3D AI: pipeline game/film, prototyping cepat (Meshy, Luma Genie, Kaedim — dengan catatan lisensi/provenance). AR: retail, museum, field service (Android Scene Viewer, iOS Quick Look/USDZ, WebXR Device API). Pesan penutup PDF `[PDF h.28]`: *"Does this look right only on the views it was trained on, or does it hold up on one it has never seen — and if I place this in the real world, is it the size it claims to be?"* — gunakan sebagai kompas penilaian hasil.

### 14.6 Cakupan audit atas PDF (self-check penyusun)

Tercakup penuh: Learning Outcomes (§3.2), seluruh Preliminary Study Q1–Q5 (§8A), ketentuan Bagian 5–9 PDF sebagai teori (§7), Software/Tooling dan perintah (§7.5, §14.1), Case Study & kegagalan umum (§7.6), Pitfalls 12.1–12.6 (§7.3–7.7), Foundations (§7.3, 7.6), Lab 1–3 beserta langkah (§8B–8D), Optional (§8E), Analysis A1–A5 + struktur + rubrik (§8F, §3.3). Diringkas (tidak memengaruhi soal): Motivation, tabel industri 1.3–1.4 (§14.5), diagram pipeline (§3.1). Informasi yang tidak ada di sumber telah ditandai `[TIDAK-TERSEDIA]` atau `[LUAR-PDF]`.
