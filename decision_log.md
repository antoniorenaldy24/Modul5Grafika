# Decision Log — Praktikum Modul 5: AI Graphics (Pusaka3D)

Dokumen ini mencatat seluruh keputusan desain, temuan audit kode vs modul, alternatif yang dipertimbangkan, dan rasionalisasi teknis selama pengerjaan Praktikum Modul 5.

---

## Rencana Kerja & Strategi Pengembangan (Fase 1)
- **Prinsip Utama:** *Reuse before rebuild*. Mengembangkan starter code yang ada di `Module5_Code.zip` tanpa merombak arsitektur dasar.
- **Urutan Pengerjaan:**
  1. Fase 1: Baseline audit & toolchain verification (Selesai).
  2. Fase 2: Preliminary Study (`laporan/01_preliminary_study.md`, Q1–Q5) lengkap dengan derivasi matematis dan riset insiden bertanggal.
  3. Fase 3: Lab Implementation (Lab 1: toolchain & ray ponsel; Lab 2: scene asli di `nerf_toy.py`, verifikasi finite difference & break-it script, pitfall sweep; Lab 3: regenerasi GLB/hotspots, perbaikan bug D3/D4, deploy GitHub Pages prep).
  4. Fase 4: Validasi & Eksperimen numerik aktual (mencatat semua angka transkrip mesin pengguna ke `evidence/`).
  5. Fase 5: Analysis Assignment (`laporan/02_laporan_analisis.md`, A1–A5).
  6. Fase 6 & 7: Dokumentasi akhir, pembaruan README, dan verifikasi clean-clone serta checklist.

---

## DL-001 — D1: Penanganan Artefak PPM dan Pelatihan NeRF Toy
- **Konteks/masalah:** PDF h.17 menyebutkan `data/pusaka_capture/` memuat 8 file PPM + `poses.json`. Namun pada ZIP starter hanya ada `poses.json`. Lebih jauh, fungsi `fit_nerf_toy.py` dan `nerf_bug.py` merender ulang target secara analitik berdasarkan `poses.json`.
- **Alternatif yang dipertimbangkan:**
  1. Mengubah `fit_nerf_toy.py` agar membaca file PPM secara eksplisit dari disk.
  2. Menjalankan `capture.py` untuk menghasilkan file PPM sebagai artefak visual bukti, namun mempertahankan proses pelatihan berbasis target analitik identik agar performa numerik konsisten dengan tes.
- **Keputusan & alasan:** Memilih Alternatif 2. `capture.py` dijalankan untuk menghasilkan PPM sebagai bukti visual (sesuai registri L1-02 dan L2-04), sementara pipeline pelatihan analitik dipertahankan agar tidak terjadi diskrepansi floating-point akibat kuantisasi integer PPM 8-bit. Salinan baseline disimpan di `data/pusaka_capture_baseline/`.
- **Konsekuensi/dampak:** Sesuai dengan starter dan `tests.py`. Disebutkan secara transparan di laporan.

---

## DL-002 — D2: Isolasi Screenshot dan Tidak Menimpa Bukti Bawaan
- **Konteks/masalah:** Starter menyertakan 4 screenshot referensi milik pembuat modul di `ar_app/screenshots/`. Skrip `verify_ar_app.py` secara default menimpa `m5_ar_overview.png`.
- **Alternatif yang dipertimbangkan:**
  1. Membiarkan skrip menimpa gambar bawaan.
  2. Menjaga file starter tetap utuh dalam commit baseline dan mengarahkan bukti pengujian otomatis baru ke `evidence/lab3/` atau membiarkan pengguna mengambil screenshot sendiri.
- **Keputusan & alasan:** Memilih Alternatif 2. Sesuai aturan emas: agent tidak membuat gambar bukti untuk laporan. Screenshot starter dipertahankan, dan semua tangkapan layar laporan diserahkan kepada pengguna melalui placeholder registri.
- **Konsekuensi/dampak:** Integritas akademik terjaga, tidak ada klaim palsu atas kepemilikan screenshot.

---

## DL-003 — D3: Perbaikan Sinkronisasi Bahasa pada Panel Terbuka AR App
- **Konteks/masalah:** PDF h.20 menyatakan toggle bahasa "swaps every open and future panel". Pada kode starter `ar_app/app.js`, event listener `langToggle` hanya memperbarui teks kuis jika panel terbuka, tetapi tidak memperbarui `#info-title` dan `#info-text` dari panel yang sedang terbuka.
- **Alternatif yang dipertimbangkan:**
  1. Membiarkan bug bawaan karena `verify_ar_app.py` lolos akibat klik ulang hotspot.
  2. Memperbaiki `app.js` dengan menyimpan referensi `currentHotspot` yang sedang aktif, lalu saat toggle bahasa ditekan, merender ulang teks panel info secara otomatis tanpa memerlukan klik ulang dari pengguna.
- **Keputusan & alasan:** Memilih Alternatif 2. Perbaikan ini memenuhi spesifikasi PDF h.20 secara presisi dan meningkatkan kualitas interaktivitas UX.
- **Konsekuensi/dampak:** Mengubah `ar_app/app.js`, menambahkan pengujian pada `verify_ar_app.py` untuk memvalidasi perubahan teks tanpa klik ulang.

---

## DL-004 — D4: Mekanisme Oklusi Hotspot pada `<model-viewer>` v3.5.0
- **Konteks/masalah:** PDF h.20 menyatakan model-viewer melakukan occlusion-cull pada hotspot secara otomatis. Namun `style.css` starter tidak memiliki aturan `.hotspot:not([data-visible])`, dan kelas `.hotspot.hidden` tidak pernah dipakai di JS.
- **Alternatif yang dipertimbangkan:**
  1. Menambahkan CSS `:not([data-visible]) { display: none; }` secara manual.
  2. Menguji perilaku bawaan `<model-viewer>` v3.5.0 secara empiris terlebih dahulu.
- **Keputusan & alasan:** Hasil uji empiris dengan Playwright menunjukkan bahwa `<model-viewer>` v3.5.0 secara internal menerapkan reduksi opasitas ke `opacity: 0.25` pada hotspot yang terhalang/menghadap belakang, bukan menghilangkannya secara total. Untuk memberikan efek occlusion-cull visual yang tegas (sesuai istilah PDF), kita dapat mendukung styling CSS `opacity: 0` atau `display: none` ketika atribut `data-visible` tidak aktif jika dikonfigurasi, atau mendokumentasikan perilaku bawaan opacity 0.25 secara akurat.
- **Konsekuensi/dampak:** Analisis oklusi di A4 didasarkan pada temuan empiris nyata.

---

## DL-005 — D5: Dimensi Nyata Model Kuil (`pusaka_temple.glb`)
- **Konteks/masalah:** Komentar di `make_temple_glb.py` menyebutkan model berukuran ~46 cm. Namun pengukuran bounding box matematis dan eksekusi menunjukkan dimensi aktual adalah `X: [-0.12, 0.12]`, `Y: [0, 0.42]`, `Z: [-0.12, 0.12]`, yaitu tinggi 0.42 m (42 cm).
- **Alternatif yang dipertimbangkan:**
  1. Mengubah geometri agar menjadi 46 cm.
  2. Mempertahankan geometri asli (0.42 m) dan melaporkan ukuran terukur yang jujur.
- **Keputusan & alasan:** Memilih Alternatif 2. Menggunakan ukuran terukur 0.42 m di seluruh dokumentasi dan laporan.
- **Konsekuensi/dampak:** Angka konsisten dan jujur terhadap data biner model.

---

## DL-006 — D6 & D8: Pembersihan Rujukan Fiktif dan Perintah Bersih README
- **Konteks/masalah:** `README.md` starter merujuk ke file yang tidak ada di ZIP (`Module5_EN.tex`, `../../figures/make_figures_m5.py`, path `code/Module5`).
- **Alternatif yang dipertimbangkan:**
  1. Membiarkan README apa adanya.
  2. Memperbarui README agar hanya merefleksikan file yang nyata ada di repositori dan instruksi eksekusi yang tepat dari `PROJECT_ROOT`.
- **Keputusan & alasan:** Memilih Alternatif 2 pada Fase 6.
- **Konsekuensi/dampak:** Dokumentasi dapat direproduksi dengan bersih oleh penguji.

---

## DL-007 — D7: Jumlah Parameter Voxel Grid 12³
- **Konteks/masalah:** PDF h.22 menyebutkan "~10,000 voxel parameters".
- **Alternatif yang dipertimbangkan:**
  1. Mengutip angka pembulatan modul ~10.000.
  2. Menjelaskan kalkulasi eksak: $12^3 = 1.728$ voxel. Tiap voxel memiliki 1 parameter densitas mentah ($\sigma_\text{raw}$) dan 3 parameter warna mentah ($c_\text{raw}$), sehingga total eksak parameter adalah $1.728 \times 4 = 6.912$ parameter.
- **Keputusan & alasan:** Memilih Alternatif 2 dengan mencatat pembulatan ~10.000 dari teks modul sebagai estimasi kasar.
- **Konsekuensi/dampak:** Penjelasan teknis sangat akurat dan terbukti di viva.

---

## DL-008 — D11: Penanganan Singularitas pada `backward_grid`
- **Konteks/masalah:** Fungsi `backward_grid` memulihkan $T$ dengan pembagian `weights / clip(alpha, 1e-8)` dan melakukan pemotongan suku belakang saat $\alpha \ge 1 - 10^{-9}$. Derivasi matematis eksak sebenarnya menunjukkan $\partial C / \partial \alpha_k = T_k (c_k - B_k)$ tanpa perlu membagi dengan $(1 - \alpha_k)$.
- **Alternatif yang dipertimbangkan:**
  1. Mengubah implementasi `backward_grid` di `nerf_toy.py`.
  2. Mempertahankan kode starter karena lolos verifikasi finite difference ($4.89 \times 10^{-11}$) dan mendokumentasikan keterbatasan ini sebagai poin refleksi / analisis limitasi di laporan dan persiapan viva.
- **Keputusan & alasan:** Memilih Alternatif 2 (aturan *reuse before rebuild* dan *non-destructive modification*).
- **Konsekuensi/dampak:** Kode tetap stabil dan kompatibel dengan benchmark modul.

---

## DL-009 — D12: Penambahan Bentuk Scene Asli pada `scene_density_color`
- **Konteks/masalah:** Lab 2.1b mewajibkan penambahan satu bentuk asli pada adegan analitik di `nerf_toy.py`. Penambahan bentuk dapat memengaruhi hasil MSE dan selisih PSNR novel view.
- **Alternatif yang dipertimbangkan:**
  1. Mengganti bentuk candi bawaan.
  2. Menambahkan objek pendamping (misal: altar/stupa samping mini atau pilar gapura) di samping candi dalam batas domain kubus $[-1, 1]^3$ dan jangkauan kamera ($near=1, far=5$), dengan parameter `SCENE_SIGMA` dan warna tersendiri.
- **Keputusan & alasan:** Memilih Alternatif 2. Struktur candi utama tetap ada, ditambahkan objek altar/arca di sisi samping.
- **Konsekuensi/dampak:** Eksistensi candi tidak hilang, adegan menjadi unik, pengujian novel view tetap valid.

---

## DL-010 — D13: Konsistensi Perhitungan Gradien dan Loss
- **Konteks/masalah:** `nerf_toy.py` menggunakan `d_image = 2 * diff / n_pix` di mana `n_pix = W * H * n_views`. Loss yang diminimalkan secara analitik adalah $\frac{1}{N_\text{pix}} \sum \|C - C^*\|^2$, sedangkan MSE yang dicetak dibagi lagi dengan 3 kanal warna.
- **Keputusan:** Menjelaskan perbedaan faktor skalar ini dalam laporan tanpa mengubah kode, agar penjelasan teoretis konsisten dengan implementasi numerik.

---

## DL-011 — Format Laporan Awal (Dua Dokumen Markdown Terpisah)
- **Konteks/masalah:** Pembagian laporan antara Preliminary Study (dikumpulkan sebelum lab) dan Laporan Analisis Lab 1–3 + Analysis Assignment.
- **Keputusan:** Awalnya membagi menjadi dua file:
  1. `laporan/01_preliminary_study.md`: Menjawab Q1–Q5 lengkap dengan rumus KaTeX, diagram teks ASCII, dan placeholder gambar P-01..P-03.
  2. `laporan/02_laporan_analisis.md`: Menjawab Lab 1–3 dan A1–A5 sesuai hierarki resmi PDF h.28.
- **Konsekuensi/dampak:** Struktur rapi, namun membutuhkan penggabungan jika pengguna menghendaki satu laporan utuh.

---

## DL-012 — Format Laporan Tunggal Tanya Jawab Terpadu (Unified Q&A Practicum Report)
- **Konteks/masalah:** Permintaan pengguna untuk menyatukan seluruh laporan dari Tugas Pendahuluan (Q1–Q5), Pelaksanaan Lab (Lab 1–3), hingga Tugas Analisis (A1–A5) ke dalam satu berkas laporan komprehensif berformat tanya-jawab (Q&A). Instruksi spesifik meminta agar jawaban dijabarkan secara ringkas dan padat untuk bagian Lab dan Analisis, namun diberikan ruang lebih mendalam dan detail untuk Bagian Tugas Pendahuluan (Preliminary Study).
- **Alternatif yang dipertimbangkan:**
  1. Menggabungkan kedua dokumen secara mentah tanpa penyesuaian gaya bahasa atau redundansi.
  2. Menyusun dokumen terpadu baru `laporan/laporan_praktikum_modul5.md` yang mengadopsi format Tanya-Jawab murni, menyajikan Bagian I (Q1–Q5) secara mendalam lengkap dengan derivasi matematis dan tinjauan etika historis bertanggal, serta menyajikan Bagian II (Lab 1–3) dan Bagian III (A1–A5) secara ringkas, padat, berbasis fakta transkrip aktual, dilengkapi Matriks Penelusuran Tugas dan 27 Placeholder Gambar terstandarisasi.
- **Keputusan & alasan:** Memilih Alternatif 2. Dokumen terpadu ini mempermudah pembacaan, penilaian asisten, dan konversi ke format `.docx`/PDF tugas akhir praktikum tanpa mengorbankan ketelitian teknis sedikit pun.
- **Konsekuensi/dampak:** File `laporan/laporan_praktikum_modul5.md` menjadi artefak laporan utama, sementara `01_preliminary_study.md` dan `02_laporan_analisis.md` tetap dipertahankan sebagai dokumen modular pendukung.

---

## DL-013 — Otomasi Pembangkitan Gambar Teknis & Pemisahan Bukti Fisik (`generate_report_figures.py`)
- **Konteks/masalah:** Pengguna menanyakan apakah seluruh gambar laporan dapat dibuatkan secara otomatis melalui skrip Python.
- **Alternatif yang dipertimbangkan:**
  1. Menolak dan meminta pengguna mengambil 100% dari 27 gambar secara manual satu per satu.
  2. Membuat gambar palsu untuk seluruh item termasuk memalsukan foto kamera ponsel fisik.
  3. Mengotomasi seluruh gambar komputasi/teknis (diagram vektor, plot kurva MSE, komparasi citra PPM, tangkapan layar antarmuka Web AR via Playwright, dan kartu terminal PowerShell berbasis transkrip nyata), sembari secara tegas memisahkan 4 item fisik/otentikasi pribadi (foto kertas coretan tangan L1-03, foto kamera ponsel sesi AR L3-07, foto skala pembanding fisik L3-08, dan screenshot peramban URL HTTPS GitHub Pages L3-10) agar tetap diambil langsung oleh pengguna.
- **Keputusan & alasan:** Memilih Alternatif 3. Ini memberikan efisiensi maksimal bagi pengguna (menghemat waktu pembuatan 21 gambar visual teknis) sekaligus melindungi integritas akademik mahasiswa saat sidang lisan (viva) yang menuntut keaslian bukti fisik perangkat.
- **Konsekuensi/dampak:** Dibuat skrip `generate_report_figures.py`. Berhasil menghasilkan 21 berkas PNG berkualitas tinggi langsung ke direktori `evidence/`. Pengguna hanya perlu melengkapi 4 foto/tangkapan layar fisik.
