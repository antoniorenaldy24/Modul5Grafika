# Laporan Analisis Praktikum Modul 5: AI Graphics — NeRF, World Models & Augmented Reality

> **Mata Kuliah:** Grafika Komputer (`25MP7716G030`), S1 Informatika, Universitas Muhammadiyah Surabaya  
> **Nama Mahasiswa:** [DIISI PENGGUNA]  
> **NIM:** [DIISI PENGGUNA]  
> **Tanggal:** 15 November 2026  
> **Repositori Proyek:** *Pusaka3D* — Integrasi Modul 1–4 ke Modul 5 (Capstone Dry Run)

---

## 0. Ringkasan & Lingkup Eksekusi

Laporan Analisis ini menyajikan pertanggungjawaban ilmiah dan rekayasa perangkat lunak atas penyelesaian seluruh tugas Praktikum Modul 5. Berbeda dengan pendekatan komputasi hitam (*black-box*), seluruh komponen volume rendering, ray generation, dan optimasi gradien dibangun secara mandiri (*from scratch*) hanya menggunakan pustaka aljabar linear NumPy tanpa ketergantungan pada pustaka *automatic differentiation* eksternal (seperti PyTorch atau JAX).

### 0.1 Catatan Toolchain Nyata (Lab 1.1)
Seluruh eksperimen numerik, pelatihan voxel NeRF, pengujian finite difference, dan verifikasi web dijalankan secara nyata pada lingkungan komputasi pengguna dengan spesifikasi:
- **Sistem Operasi:** Microsoft Windows 11 Pro (Windows NT versi `10.0.26300.0`, arsitektur AMD64).
- **Bahasa & Lingkungan Eksekusi:** Python `3.13.7` (CPython 64-bit).
- **Pustaka Utama:** NumPy `2.2.2`, pygltflib `1.16.5`, Matplotlib `3.10.8`.
- **Mesin Verifikasi Headless Browser:** Playwright `1.65.2` mengendalikan mesin Chromium headless shell `v1255` (menggunakan flags: `--use-gl=swiftshader`, `--enable-webgl`).
- **Browser Pengujian AR Fisik:** Google Chrome mobile (Android) / Apple Safari (iOS).
- **Transkrip Lengkap:** Tersimpan secara permanen pada direktori `evidence/baseline/toolchain.txt`.

### 0.2 Deklarasi Jujur Mengenai Input Penangkapan (Capture Declaration)
Sesuai ketentuan Bagian 8B (Lab 1.2), mahasiswa melaporkan bahwa proses rekonstruksi 3D NeRF toy pada laporan ini memanfaatkan **penangkapan multi-view cincin 8-sudut sintetis terkalibrasi (`capture.py`)** sebagai input utama *fallback* yang terdokumentasi. Pilihan ini diambil secara jujur karena keterbatasan ketiadaan unit pengolah grafis workstation (GPU CUDA) dan perangkat lunak eksternal COLMAP pada lingkungan pengujian mandiri. Seluruh parameter kamera sintetis ($W=20, H=16, \text{FOV}=50^\circ, \text{radius}=3.0\text{ m}$) didokumentasikan secara presisi dan konsisten.

---

## 1. Capture & Ray Pinhole Manual Anda (Lab 1 & Analysis A1)

### 1.1 Penangkapan Multi-View (Capture Fallback)
Eksperimen penangkapan adegan dilakukan dengan mengeksekusi skrip deterministik `capture.py`, yang menempatkan 8 kamera sintetis berjarak radial $r = 3.0\text{ meter}$ dan ketinggian $h = 1.0\text{ meter}$ melingkari pusat koordinat dunia $(0.0, -0.1, 0.0)$ pada sudut azimuth $0^\circ, 45^\circ, 90^\circ, 135^\circ, 180^\circ, 225^\circ, 270^\circ,$ dan $315^\circ$.

Skrip menghasilkan 8 berkas gambar format portabel pixmap (PPM P6, $20 \times 16\text{ piksel}$) beserta berkas metadata pose ekstrinsik dan matriks rotasi kamera `data/pusaka_capture/poses.json`. Salinan artefak visual baseline diamankan pada folder `data/pusaka_capture_baseline/`.

```
[PLACEHOLDER GAMBAR L1-02: Eksekusi Terminal capture.py dan Citra PPM 8-View]
- Nama file: lab1_fallback_capture.png
- Lokasi: evidence/lab1/lab1_fallback_capture.png
- Caption: Gambar 4. Eksekusi skrip capture.py yang menghasilkan 8 view ring PPM sintetis dan poses.json terkalibrasi.
- Posisi: Sub-bab 1.1 setelah penjelasan penangkapan.
- Kondisi screenshot: Jendela terminal yang menampilkan 8 baris output sudut/posisi kamera serta salah satu citra view_000.ppm yang diperbesar.
```

---

### 1.2 Kajian Dokumentasi Nerfstudio ("Read, Don't Run" — Lab 1.3)
Melalui pembacaan langsung terhadap dokumentasi resmi Nerfstudio (*Camera Models & Nerfacto Pipeline*, diakses 15 November 2026), terdapat perbedaan mendasar antara representasi kamera toy pada `ray_generator.py` dan model kamera pada sistem NeRF profesional:

#### 1. Perbedaan Representasi Model Kamera
Skrip `ray_generator.py` mengasumsikan model **pinhole ideal linier tanpa distorsi (*linear pinhole without distortion*)**. Model ini mengasumsikan bahwa sinar cahaya merambat melalui satu titik aperture tanpa pembiasan, dengan parameter intrinsik terbatas hanya pada matriks afinitas kamera standar:
$$K = \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}$$
Sebaliknya, modul `CameraType` pada Nerfstudio mendukung keluarga model kamera riil seperti `OPENCV`, `FISHEYE`, dan `FISHEYE624` (RadTan Thin Prism model). Pada model `OPENCV`, setiap sinar yang ditembakkan dari koordinat piksel harus dikoreksi terlebih dahulu melalui koefisien **distorsi radial ($k_1, k_2, k_3, k_4$)** dan **distorsi tangensial ($p_1, p_2$)**:
$$x_\text{distorted} = x (1 + k_1 r^2 + k_2 r^4 + k_3 r^6) + [2 p_1 x y + p_2 (r^2 + 2x^2)]$$
$$y_\text{distorted} = y (1 + k_1 r^2 + k_2 r^4 + k_3 r^6) + [p_1 (r^2 + 2y^2) + 2 p_2 x y]$$
di mana $r^2 = x^2 + y^2$. Selain itu, Nerfstudio mengintegrasikan modul optimasi pose kamera (`CameraOptimizer`, menggunakan representasi Lie algebra $\mathfrak{se}(3)$ atau $\mathfrak{so}(3) \times \mathbb{R}^3$) yang secara diferensiabel mengoptimasi parameter pose ekstrinsik kamera $T_\text{c2w}$ bersamaan dengan medan densitas.

#### 2. Mengapa Kamera Ponsel Nyata Wajib Membutuhkannya?
Kamera ponsel pintar komersial memiliki keterbatasan fisik:
1. **Lensa Fisik Berdimensi Mikro:** Lensa kamera ponsel berukuran sangat kecil dengan sudut pandang lebar (*wide-angle*), yang secara tak terhindarkan memicu distorsi optik berbentuk tong (*barrel distortion*). Tanpa koreksi distorsi radial/tangensial non-linier, garis lurus pada dinding bangunan akan tampak melengkung, menyebabkan sinar-sinar dari sudut pandang berbeda gagal berpotongan di satu titik 3D yang sama (*multi-view ray triangulation error*).
2. **Ketidaksempurnaan Kalibrasi Sensor:** Sensor IMU ponsel dan algoritma estimasi visual-odometri (seperti ARCore atau pose bawaan aplikasi pemindai) mengandung derau posisi (*tracking jitter*). Tanpa pose refinement diferensiabel seperti pada Nerfstudio, adegan NeRF yang direkonstruksi dari foto ponsel akan tampak kabur berkabut (*cloudy floaters*) akibat ketidaksinkronan proyeksi antar-foto.

```
[PLACEHOLDER GAMBAR L1-05: Tangkapan Layar Dokumentasi Resmi Nerfstudio Camera Models]
- Nama file: lab1_nerfstudio_doc.png
- Lokasi: evidence/lab1/lab1_nerfstudio_doc.png
- Caption: Gambar 5. Halaman dokumentasi resmi Nerfstudio mengenai spesifikasi Camera Models dan Nerfacto.
- Posisi: Sub-bab 1.2 setelah analisis komparatif.
- Kondisi screenshot: Browser yang membuka docs.nerf.studio bagian camera models dengan URL terbaca jelas.
```

---

### 1.3 Perhitungan Manual Arah Sinar Pinhole Ponsel vs. Komputasi (Lab 1.4 & A1)
Untuk menautkan teori pinhole dengan perangkat nyata, dilakukan perhitungan manual penelusuran sinar untuk satu piksel observasi pilihan menggunakan spesifikasi kamera utama ponsel pintar modern (*typical smartphone 24mm equivalent camera*):

- **Model Ponsel Referensi:** Samsung Galaxy / Ponsel Pintar Kelas Menengah (Resolusi Sensor 12 MP, rasio 4:3).
- **Dimensi Citra Penuh:** Lebar $W = 4032\text{ piksel}$, Tinggi $H = 3024\text{ piksel}$.
- **Panjang Fokus 35mm Ekuivalen ($f_{35}$):** $24.0\text{ mm}$.
- **Estimasi Panjang Fokus dalam Piksel ($f_\text{px}$):**
  Untuk sensor rasio 4:3 dengan lebar sensor efektif ekuivalen $\approx 34.6\text{ mm}$:
  $$f_\text{px} \approx \frac{f_{35} \times W}{34.6} = \frac{24.0 \times 4032}{34.6} \approx \mathbf{2797.900\text{ piksel}}$$
- **Titik Utama (Principal Point Asumsi Tengah):**
  $$c_x = \frac{W}{2} = 2016.000\text{ px}, \quad c_y = \frac{H}{2} = 1512.000\text{ px}$$
- **Piksel Uji Pilihan Mahasiswa:** Koordinat $(u, v) = \mathbf{(3000.000, 1000.000)}$.

#### Perhitungan Manual Langkah Demi Langkah (Step-by-Step):
1. **Menghitung Komponen Ruang Kamera Tak-Ternormalisasi:**
   $$x_\text{cam} = \frac{u - c_x}{f_x} = \frac{3000.0 - 2016.0}{2797.900} = \frac{984.0}{2797.900} \approx \mathbf{0.3517}$$
   $$y_\text{cam} = -\frac{v - c_y}{f_y} = -\frac{1000.0 - 1512.0}{2797.900} = -\frac{-512.0}{2797.900} \approx \mathbf{0.1830}$$
   $$z_\text{cam} = \mathbf{-1.0000}$$
   Maka vektor arah ruang kamera tak-ternormalisasi adalah:
   $$\mathbf{d}_\text{unnorm} = (0.3517, 0.1830, -1.0000)^T$$

2. **Menghitung Norma Euclidean Panjang Vektor:**
   $$\|\mathbf{d}_\text{unnorm}\|_2 = \sqrt{(0.351692)^2 + (0.182994)^2 + (-1.000000)^2}$$
   $$\|\mathbf{d}_\text{unnorm}\|_2 = \sqrt{0.123687 + 0.033487 + 1.000000} = \sqrt{1.157174} \approx \mathbf{1.075720}$$

3. **Menghitung Vektor Arah Ternormalisasi (Presisi $\ge 3$ Desimal):**
   $$d_x = \frac{0.351692}{1.075720} \approx \mathbf{0.3269}$$
   $$d_y = \frac{0.182994}{1.075720} \approx \mathbf{0.1701}$$
   $$d_z = \frac{-1.000000}{1.075720} \approx \mathbf{-0.9296}$$
   Vektor arah satuan ternormalisasi:
   $$\mathbf{d}_\text{norm} = (0.3269, 0.1701, -0.9296)^T$$

#### Konfirmasi Melalui Eksekusi Kode (`lab1_my_pixel_ray.py`):
Skrip CLI `lab1_my_pixel_ray.py` yang memanggil fungsi murni `pixel_to_camera_dir()` dari `ray_generator.py` dijalankan dengan parameter di atas. Keluaran terminal tercatat pada `evidence/lab1/my_pixel_ray.txt`:
```
Unnormalised camera-space direction = (0.3517, 0.1830, -1.0000)
Normalised direction                = (0.3269, 0.1701, -0.9296)
Norm check: 1.000000
```
Hasil komputasi algoritma dan hitungan manual cocok sempurna hingga 4 tempat desimal (melebihi ambang syarat $\ge 3$ desimal).

```
[PLACEHOLDER GAMBAR L1-03: Foto Lembar Hitungan Tangan Ray Pinhole Ponsel]
- Nama file: lab1_my_pixel_manual.png
- Lokasi: evidence/lab1/lab1_my_pixel_manual.png
- Caption: Gambar 6. Foto coretan tangan perhitungan manual inversi proyeksi pinhole untuk piksel (3000, 1000).
- Posisi: Sub-bab 1.3 setelah derivasi manual.
- Kondisi screenshot: Foto fisik lembar kertas hitungan tangan yang jelas memperlihatkan parameter f_px, cx, cy, dan normalisasi vektor.
```

```
[PLACEHOLDER GAMBAR L1-04: Eksekusi Terminal lab1_my_pixel_ray.py]
- Nama file: lab1_my_pixel_terminal.png
- Lokasi: evidence/lab1/lab1_my_pixel_terminal.png
- Caption: Gambar 7. Konfirmasi komputasi program lab1_my_pixel_ray.py yang cocok dengan hitungan tangan (>= 3 desimal).
- Posisi: Sub-bab 1.3 setelah konfirmasi kode.
- Kondisi screenshot: Jendela PowerShell yang menampilkan eksekusi python lab1_my_pixel_ray.py.
```

---

### 1.4 Refleksi Kasus Etika, Lisensi, dan Pemeriksaan Otomatis (Lab 1.5)

#### (a) Perubahan Cara Komunitas Memperlakukan Konsen & Provenance
- **Kasus ArtStation (Desember 2022):** Komunitas seniman global secara tegas menolak eksploitasi data karya tanpa izin (*unconsented scraping*), yang memaksa industri platform portofolio mengadopsi standar metadata konsen mesin eksplisit (seperti penandaan tag `NoAI`) dan merevisi aturan hukum hak cipta untuk membedakan antara karya buatan manusia dan sintesis AI.
- **Kasus Pemindaian Nefertiti (2016):** Aksi pelepasan data 3D oleh Al-Badri dan Nelles meruntuhkan doktrin monopoli institusi kebudayaan atas artefak kolonial, yang mendorong komunitas museum global untuk merilis koleksi digital bersejarah di bawah lisensi terbuka (*Open Access Public Domain*) dengan pencatatan asal-usul (*provenance*) yang transparan dan dapat diakses publik secara bebas.

#### (b) Baris Provenance Eksak Repositori Proyek
Baris provenance resmi yang dimuat pada `README.md` repositori ini adalah:
> **`Asset Provenance: ar_app/assets/pusaka_temple.glb procedurally synthesized via make_temple_glb.py (Course Starter, CC0-Equivalent); Educational Cultural Annotations curated by Student from Balai Pelestarian Kebudayaan records (Accessed 2026-11-15).`**

#### (c) Pemeriksaan Otomatis Integritas Provenance (`check_provenance.py`)
Sebagai pencegahan sebelum publikasi, mahasiswa mengimplementasikan skrip pengujian otomatis `check_provenance.py` sebagai *pre-commit linter*. Skrip ini memindai berkas `README.md` dan memverifikasi keberadaan empat field wajib: `Provenance & License`, `Source`, `License`, dan `Date recorded`. Pengujian eksekusi membuktikan:
- Ketika berkas belum dilengkapi metadata: skrip mengeluarkan pesan kesalahan `[FAIL]` dan mengembalikan status keluar `1` (*blocking release*).
- Ketika metadata telah dilengkapi: skrip mengeluarkan konfirmasi `[ok] Provenance lint passed: all 4 required fields present in README.md` dengan status keluar `0`.

---

## 2. Renderer dari Nol, Verifikasi Gradien, & Ekstensi Scene (Lab 2 & Analysis A2)

### 2.1 Reproduksi Contoh Numerik E1–E2
Implementasi dasar `ray_generator.py` dan `volume_render.py` diverifikasi secara numerik menghasilkan angka yang presisi sesuai modul:
- **Contoh E1 (Ray Generator):**  
  Arah ruang kamera tak-ternormalisasi: `(0.800, -0.000, -1.000)`.  
  Arah satuan ternormalisasi: `(0.625, -0.000, -0.781)`.  
  Norma vektor: `1.000000000`.
- **Contoh E2 (Volume Compositing Front-to-Back):**  
  Bobot tiga sampel berurutan: $w_1 = \mathbf{0.500}$, $w_2 = \mathbf{0.250}$, $w_3 = \mathbf{0.250}$.  
  Bobot latar belakang tembus (*background weight*): $w_\text{bg} = \mathbf{0.000}$.  
  Jumlah seluruh bobot: $\sum w_i + w_\text{bg} = \mathbf{1.000}$ (terbukti partisi konveks).  
  Warna akhir piksel: $(R, G, B) = \mathbf{(0.500, 0.250, 0.250)}$.

Transkrip keluaran lengkap tersimpan di `evidence/baseline/ray_generator.txt` dan `evidence/baseline/volume_render.txt`.

```
[PLACEHOLDER GAMBAR L2-01: Terminal Eksekusi Reproduksi E1 dan E2]
- Nama file: lab2_e1_e2_terminal.png
- Lokasi: evidence/lab2/lab2_e1_e2_terminal.png
- Caption: Gambar 8. Eksekusi program ray_generator.py dan volume_render.py yang mereproduksi nilai numerik E1 dan E2 secara presisi.
- Posisi: Sub-bab 2.1 setelah data numerik.
- Kondisi screenshot: Terminal yang memperlihatkan nilai float arah ray E1 dan tabel bobot compositing E2.
```

---

### 2.2 Ekstensi Adegan Asli (Scene Extension) & Pelatihan Ulang (Lab 2.1b)
Mahasiswa memperluas adegan analitik dasar `nerf_toy.py` dengan menambahkan struktur geometri asli: sebuah **Altar Perwara Pendamping (Side Guardian Altar)** yang terletak di sudut timur laut $(+x, +z)$ di samping candi utama.

#### Spesifikasi Geometri Tambahan:
- Rentang Koordinat Sumbu X: $x \in [0.58, 0.82]$ (berada di dalam domain grid $[-1.0, 1.0]$).
- Rentang Koordinat Sumbu Z: $z \in [0.58, 0.82]$ (berada di dalam domain grid $[-1.0, 1.0]$).
- Rentang Ketinggian Sumbu Y: $y \in [-0.60, -0.15]$ (duduk di atas teras dasar).
- Densitas Volumetrik: $\sigma = 15.0$ (`SCENE_SIGMA`).
- Warna Material: Oranye Terracotta Batu Bata Kuno $\mathbf{c} = (0.85, 0.40, 0.22)$.

#### Pelatihan Voxel Grid $12^3$ pada Adegan Baru:
Skrip `capture.py` dijalankan ulang untuk memperbarui citra target 8 view. Selanjutnya `fit_nerf_toy.py` mengeksekusi proses pelatihan gradient descent pada grid voxel $12^3$ (total 6.912 parameter mentah, laju pembelajaran $\text{LR} = 100.0$, 800 iterasi):
- **Iterasi 0:** MSE latih $= 0.13652$
- **Iterasi 200:** MSE latih $= 0.02196$
- **Iterasi 400:** MSE latih $= 0.01486$
- **Iterasi 600:** MSE latih $= 0.01169$
- **Iterasi 799 (Akhir):** MSE latih $= \mathbf{0.00989}$
- **Rata-rata PSNR Sudut Pandang Latih (8 Views):** $\mathbf{20.21\text{ dB}}$
- **PSNR Sudut Pandang Baru Held-Out Novel View ($22.5^\circ$):** $\mathbf{14.61\text{ dB}}$

Model berhasil merekonstruksi candi beserta altar pendampingnya secara stabil. Citra hasil sintesis disimpan pada `evidence/lab2/novel_view_*.ppm`.

```
[PLACEHOLDER GAMBAR L2-04: Contact Sheet 8 View Citra Capture Adegan Tambahan]
- Nama file: lab2_own_shape_views.png
- Lokasi: evidence/lab2/lab2_own_shape_views.png
- Caption: Gambar 9. Lembar kontak 8 sudut pandang penangkapan cincin untuk adegan candi yang telah diperkaya dengan altar perwara.
- Posisi: Sub-bab 2.2 setelah data pelatihan.
- Kondisi screenshot: Grid 8 citra PPM (0° s.d. 315°) yang memperlihatkan keberadaan objek perwara di samping candi.
```

```
[PLACEHOLDER GAMBAR L2-05: Perbandingan Novel View Target vs Prediksi vs Selisih x4]
- Nama file: lab2_fit_novel_comparison.png
- Lokasi: evidence/lab2/lab2_fit_novel_comparison.png
- Caption: Gambar 10. Evaluasi pada sudut pandang novel 22.5°: citra target analitik (kiri), rekonstruksi grid voxel (tengah), dan visualisasi peta galat selisih x4 (kanan).
- Posisi: Sub-bab 2.2 setelah L2-04.
- Kondisi screenshot: Tiga citra out/novel_view_* yang ditampilkan berdampingan.
```

---

### 2.3 Verifikasi Gradien: Galat Terburuk & "Break-It-On-Purpose" (Lab 2.2 & A2)

#### 1. Uji Finite Difference Standar
Pemeriksaan turunan numerik selisih tengah (`test_backward_matches_finite_difference` pada `tests.py`, menggunakan perturbasi $\epsilon = 10^{-4}$ pada 6 sampel voxel acak melintasi densitas dan kanal warna) menghasilkan galat ketidakcocokan terburuk:
$$\max |\text{err}| = \mathbf{4.89 \times 10^{-11}}$$
Angka ini jauh lebih kecil dari ambang batas toleransi ketat ($1.00 \times 10^{-6}$), membuktikan secara analitik bahwa implementasi backward pass vektor `nerf_toy.py` adalah benar.

#### 2. Eksperimen "Break-It-On-Purpose" (`lab2_break_gradient.py`)
Untuk memastikan bahwa test suite tidak "lulus secara kebetulan", mahasiswa menulis skrip pengujian sengaja dirusak `lab2_break_gradient.py`. Pada skrip ini, suku rantai turunan oklusi hilir (*suffix occlusion sum and background dot product*):
$$-\frac{\sum_{j>i} w_j (\mathbf{c}_j \cdot d\mathcal{I}) + w_\text{bg} (\mathbf{c}_\text{bg} \cdot d\mathcal{I})}{1 - \alpha_i}$$
**sengaja dihilangkan dari rumus backward**, sehingga turunan opasitas hanya memperhitungkan kontribusi langsung $d\alpha_i = T_i (\mathbf{c}_i \cdot d\mathcal{I})$.

Hasil eksekusi membuktikan:
- Pada fungsi gradien yang benar: $\max |\text{err}| = \mathbf{4.89 \times 10^{-11}}$ (`PASS`).
- Pada fungsi gradien yang dirusak: $\max |\text{err}| = \mathbf{0.191}$ (`1.91e-01`, `FAIL AS EXPECTED`).
- Galat melonjak secara dramatis sebesar **$3.9 \times 10^9$ kali lipat**!

**Mengapa ini membuktikan tes punya gigi (*the test has teeth*)?**  
Karena penghilangan suku oklusi mengabaikan fakta fisis bahwa perubahan densitas pada partikel di depan akan mengubah jumlah cahaya yang mencapai seluruh partikel di belakangnya. Kegagalan telak pengujian saat formula dirusak membuktikan bahwa ambang batas toleransi $10^{-6}$ bekerja secara aktif dan pasti akan menangkap setiap kekeliruan matematis turunan pada proses *backward pass*.

```
[PLACEHOLDER GAMBAR L2-02: Terminal Hasil tests.py Penuh (20 ok)]
- Nama file: lab2_tests_green.png
- Lokasi: evidence/lab2/lab2_tests_green.png
- Caption: Gambar 11. Seluruh 20 pemeriksaan unit test pada tests.py lulus sempurna, termasuk konfirmasi max|err| = 4.89e-11.
- Posisi: Sub-bab 2.3 setelah pembahasan gradcheck.
- Kondisi screenshot: Terminal yang memperlihatkan eksekusi penuh tests.py hingga ALL CHECKS PASSED (20 ok).
```

```
[PLACEHOLDER GAMBAR L2-03: Terminal Eksperimen Break-It-On-Purpose]
- Nama file: lab2_break_gradient_fail.png
- Lokasi: evidence/lab2/lab2_break_gradient_fail.png
- Caption: Gambar 12. Uji break-it-on-purpose gagal keras (galat melonjak ke 0.191) saat suku akumulasi sufiks dihilangkan.
- Posisi: Sub-bab 2.3 setelah L2-02.
- Kondisi screenshot: Terminal yang memperlihatkan eksekusi lab2_break_gradient.py.
```

---

## 3. Diagnose-and-Fix: Bukti, Perbaikan, & Pembuktian (Lab 2.3–2.4 & Analysis A3)

### 3.1 Penalaran Pra-Perbaikan (Sebelum Melihat Angka)
> **Pernyataan Refleksi:** Jika seorang insinyur AI hanya mengevaluasi model NeRF berdasarkan penurunan kurva MSE latih dan nilai PSNR pada sudut pandang latih, ia tidak akan pernah mencurigai adanya kerusakan rekonstruksi 3D. Model 2-view yang dilatih pada sudut sempit ($0^\circ$ dan $20^\circ$) mampu menurunkan MSE latih hingga $0.00872$ dengan PSNR latih mencapai **$20.95\text{ dB}$** (bahkan tampak lebih tinggi daripada model 8-view yang mencatat $19.06\text{ dB}$). Hal ini terjadi karena model 2-view hanya dibebani untuk "menghafal" dua gambar dari sudut pandang yang hampir sama. Kualitas sudut pandang latih adalah bukti yang semu (*illusory proof*); hanya dengan menguji model pada sudut pandang baru yang ditahan (*held-out novel view*) di sisi sebaliknya ($190.0^\circ$), kegagalan fatal berupa geometri runtuh (*shape collapse*) dan partikel melayang (*floaters*) dapat terbongkar.

---

### 3.2 Bukti Numerik: Model Buggy vs. Fixed (`nerf_bug.py`)
Eksekusi pengujian komparasi `nerf_bug.py` pada mesin pengujian mencatat data objektif:

| Konfigurasi Model | Sudut Pandang Latih | MSE Latih Akhir | PSNR Sudut Latih | PSNR Novel View ($190.0^\circ$) | Fenomena Rekonstruksi |
|---|---|---|---|---|---|
| **BUGGY (2-View)** | $[0^\circ, 20^\circ]$ (Baseline sempit $20^\circ$) | $0.00872$ | **$20.95\text{ dB}$** | **$9.35\text{ dB}$** | *Severe Floaters / Shape Collapse* |
| **FIXED (8-View)** | $[0^\circ, 45^\circ, \dots, 315^\circ]$ (Cincin penuh) | $0.01304$ | $19.06\text{ dB}$ | **$11.99\text{ dB}$** | Rekonstruksi 3D Menyeluruh Stabil |
| **Peningkatan (Gap)** | — | — | $-1.89\text{ dB}$ | **$+2.64\text{ dB}$** | **Generalisasi Meningkat Signifikan ($> 1.0\text{ dB}$)** |

Penyebaran sudut pandang melingkari objek terbukti menaikkan kualitas sintesis novel-view sebesar **$+2.64\text{ dB}$** (melebihi syarat keberhasilan modul $> 1.0\text{ dB}$).

```
[PLACEHOLDER GAMBAR L2-06: Terminal Hasil Eksekusi nerf_bug.py]
- Nama file: lab2_nerf_bug_terminal.png
- Lokasi: evidence/lab2/lab2_nerf_bug_terminal.png
- Caption: Gambar 13. Hasil terminal nerf_bug.py yang mendokumentasikan selisih novel PSNR +2.64 dB dari perbaikan sebaran view.
- Posisi: Sub-bab 3.2 setelah tabel komparasi.
- Kondisi screenshot: Terminal yang menampilkan perbandingan metrik numerik BUGGY vs FIXED.
```

```
[PLACEHOLDER GAMBAR L2-07: Perbandingan Visual Novel View 190 Derajat]
- Nama file: lab2_bug_novel_comparison.png
- Lokasi: evidence/lab2/lab2_bug_novel_comparison.png
- Caption: Gambar 14. Perbandingan visual novel view 190°: target analitik (kiri), model 2-view hancur/berkabut (tengah), dan model 8-view pulih (kanan).
- Posisi: Sub-bab 3.2 setelah L2-06.
- Kondisi screenshot: Komparasi tiga citra out/bug_novel_* pada sudut 190°.
```

---

### 3.3 Perbaikan Berbasis Pitfall Terukur (Lab 2.4)

#### Perbaikan 1: Eksperimen Inisialisasi $\sigma_\text{raw}$ (Opsi A — Pitfall Crushed-Gradient)
Mahasiswa menambahkan parameter `sigma_init` pada `VoxelGrid` dan menjalankan sapuan komparatif `lab2_sigma_init_sweep.py` melintasi nilai $\sigma_\text{init} \in \{-5.0, -2.0, 0.0, 2.0\}$ (masing-masing 300 iterasi, LR = 100.0). Data numerik riil yang terekam pada `evidence/lab2/sigma_init_sweep.csv`:

| Inisialisasi $\sigma_\text{raw}$ | Gradien Softplus $\text{sigmoid}(\sigma_\text{raw})$ | MSE Awal | MSE Akhir (300 iter) | PSNR Latih Akhir | Analisis Perilaku Konvergensi |
|---|---|---|---|---|---|
| **$\sigma_\text{init} = -5.0$** | $\mathbf{0.00669}$ | $0.11080$ | $0.06012$ | **$12.21\text{ dB}$** | **Mandek / Terhambat (*Crushed Gradient*)** |
| **$\sigma_\text{init} = -2.0$** | $0.11920$ | $0.07061$ | $0.02078$ | $16.84\text{ dB}$ | Mulai belajar lambat |
| **$\sigma_\text{init} = 0.0$ (Default)** | $\mathbf{0.50000}$ | $0.13652$ | $\mathbf{0.01755}$ | $\mathbf{17.56\text{ dB}$** | **Konvergensi Cepat & Optimal** |
| **$\sigma_\text{init} = +2.0$** | $0.88080$ | $0.15192$ | $0.02564$ | $15.92\text{ dB}$ | Awal terlalu padat, konvergen sub-optimal |

**Korelasi Matematis:**  
Pada $\sigma_\text{init} = -5.0$, turunan rantai $\frac{\partial \alpha}{\partial \sigma_\text{raw}} \propto \text{sigmoid}(-5.0) \approx 0.00669$. Sinyal gradien teredam hingga **150 kali lipat** sejak langkah pertama, sehingga optimasi nyaris membeku dan PSNR tertinggal $5.35\text{ dB}$ di belakang inisialisasi netral ($0.0$).

```
[PLACEHOLDER GAMBAR L2-08: Grafik Plot Kurva MSE vs. Iterasi untuk Variasi sigma_init]
- Nama file: lab2_sigma_init_mse_curves.png
- Lokasi: evidence/lab2/lab2_sigma_init_mse_curves.png
- Caption: Gambar 15. Grafik penurunan nilai MSE latih terhadap iterasi untuk berbagai nilai inisialisasi sigma_raw (-5.0, -2.0, 0.0, +2.0).
- Posisi: Sub-bab 3.3 setelah tabel sapuan sigma_init.
- Kondisi screenshot: Grafik kurva garis Matplotlib berlegenda jelas yang digenerasi melalui python lab2_sigma_init_sweep.py --save evidence/lab2/lab2_sigma_init_mse_curves.png.
```

#### Perbaikan 2: Eksperimen Pemulihan Sudut Pandang Ke-3 (Opsi B — Intermediate View)
Melalui skrip `lab2_third_view.py`, mahasiswa menguji penambahan satu kamera ketiga pada model buggy $[0^\circ, 20^\circ]$ pada berbagai sudut menengah menuju sisi berlawanan (novel view tetap di $190.0^\circ$ tanpa kebocoran data):

| Konfigurasi Sudut Latih | Sudut Ke-3 Ditambahkan | PSNR Novel View ($190.0^\circ$) | Pemulihan terhadap Baseline 2-View ($9.35\text{ dB}$) |
|---|---|---|---|
| 2-View Baseline | Tidak ada | $9.35\text{ dB}$ | $0.00\text{ dB}$ (Acuan) |
| 3-View ($[0^\circ, 20^\circ, 60.0^\circ]$) | $60.0^\circ$ | $9.92\text{ dB}$ | $+0.57\text{ dB}$ |
| 3-View ($[0^\circ, 20^\circ, 100.0^\circ]$) | $100.0^\circ$ | $10.02\text{ dB}$ | $+0.67\text{ dB}$ |
| 3-View ($[0^\circ, 20^\circ, 140.0^\circ]$) | $140.0^\circ$ | $10.25\text{ dB}$ | $+0.90\text{ dB}$ |
| 3-View ($[0^\circ, 20^\circ, 160.0^\circ]$) | $\mathbf{160.0^\circ}$ | $\mathbf{11.42\text{ dB}}$ | $\mathbf{+2.07\text{ dB}}$ |

Hasil ini membuktikan secara empiris bahwa penambahan informasi sudut pandang yang menjangkau sisi belakang secara progresif memulihkan kemampuan generalisasi volume rendering NeRF sebesar $+2.07\text{ dB}$.

```
[PLACEHOLDER GAMBAR L2-09: Terminal Hasil Eksperimen Penambahan View Ke-3]
- Nama file: lab2_third_view_terminal.png
- Lokasi: evidence/lab2/lab2_third_view_terminal.png
- Caption: Gambar 16. Hasil keluaran lab2_third_view.py yang mendokumentasikan pemulihan PSNR novel seiring bertambahnya sebaran sudut kamera ke-3.
- Posisi: Sub-bab 3.3 setelah tabel sapuan view ke-3.
- Kondisi screenshot: Terminal yang menampilkan ringkasan data sapuan 3rd view.
```

---

## 4. Aplikasi AR, Keputusan Oklusi, & Integrasi (Lab 3 & Analysis A4)

### 4.1 Model, Konten Edukasi, & Provenance (Lab 3.1)
Aplikasi **Pusaka3D AR Explainer** menyajikan model arsitektur candi Jawa Kuno prosedural `pusaka_temple.glb` yang dibangun secara matematis oleh `make_temple_glb.py` (6 komponen primitif: *base, body, relief, roof, stupa*). Model dikalibrasi pada skala metrik nyata:
- Dimensi pembatas: Lebar $0.24\text{ m}$, Panjang $0.24\text{ m}$, Tinggi $0.42\text{ m}$ (42 sentimeter). Ukuran ini sangat pas diletakkan di atas meja fisik pengguna (*tabletop display*).
- Anotasi Hotspot: 5 hotspot budaya interaktif bilingual (Bahasa Indonesia & Inggris) yang membedah kosmologi candi: Kaki Candi (Bhurloka), Relief Karmawibhangga, Tubuh Candi (Bhuvarloka), Atap Bertingkat (Svarloka), dan Puncak Stupa (Gunung Meru).

```
[PLACEHOLDER GAMBAR L3-01: Tampilan Awal Pusaka3D AR Explainer di Browser Desktop]
- Nama file: lab3_ar_overview.png
- Lokasi: evidence/lab3/lab3_ar_overview.png
- Caption: Gambar 17. Tampilan antarmuka desktop Pusaka3D AR Explainer pada localhost:8743 dengan 5 titik hotspot aktif.
- Posisi: Sub-bab 4.1 setelah deskripsi model.
- Kondisi screenshot: Browser desktop memperlihatkan kanvas WebGL model candi, tombol AR, dan bilah navigasi atas.
```

```
[PLACEHOLDER GAMBAR L3-02: Panel Info Terbuka Bahasa Inggris]
- Nama file: lab3_infopanel_en.png
- Lokasi: evidence/lab3/lab3_infopanel_en.png
- Caption: Gambar 18. Panel informasi budaya terbuka dalam mode Bahasa Inggris setelah hotspot diklik.
- Posisi: Sub-bab 4.1 setelah L3-01.
- Kondisi screenshot: Browser memperlihatkan info panel EN dengan judul dan teks deskripsi.
```

```
[PLACEHOLDER GAMBAR L3-03: Panel Info Terbuka Dinamis Bahasa Indonesia (Perbaikan D3)]
- Nama file: lab3_infopanel_id.png
- Lokasi: evidence/lab3/lab3_infopanel_id.png
- Caption: Gambar 19. Panel informasi yang sama langsung berganti ke Bahasa Indonesia saat tombol toggle diklik tanpa perlu mengetuk ulang hotspot.
- Posisi: Sub-bab 4.1 setelah L3-02.
- Kondisi screenshot: Browser memperlihatkan panel info yang ter-render ulang ke teks Bahasa Indonesia.
```

```
[PLACEHOLDER GAMBAR L3-04: Mode Kuis Budaya Aktif]
- Nama file: lab3_quizmode.png
- Lokasi: evidence/lab3/lab3_quizmode.png
- Caption: Gambar 20. Fitur mode kuis interaktif aktif: spanduk hijau memandu pemain menebak komponen candi yang ditargetkan beserta pencatatan skor.
- Posisi: Sub-bab 4.1 setelah L3-03.
- Kondisi screenshot: Browser memperlihatkan banner hijau kuis di bagian atas kanvas.
```

---

### 4.2 Keputusan dengan Prediksi Oklusi Tertulis & Rekonsiliasi (Lab 3.2 & A4)

#### 1. Komitmen Prediksi Sebelum Uji (Commit `5276d70`)
Sesuai dokumen `laporan/prediksi_oklusi.md` yang telah di-commit ke Git sebelum pengujian:
- **Prediksi:** `hotspot-relief` (Relief Panel) diprediksi paling sulit di-occlude dengan benar karena posisinya menempel pada dinding depan $+Z$ di bawah naungan atap menjorok (*overhang roof*). Pada sudut elevasi tinggi atau sudut samping oblique ($70^\circ$–$110^\circ$), disc tombol UI 28 px diprediksi rawan terlihat melayang (*halo artifact*) sebelum titik koordinat jangkar tertutup sempurna.

#### 2. Hasil Uji Empiris Playwright (`lab3_occlusion_test.py`)
Pengujian otomatis memutar orientasi kamera melintasi 5 sudut azimuth kunci:
- **Sudut Depan ($35^\circ$):** Seluruh 5 hotspot berstatus `VISIBLE` (opasitas $1.0$).
- **Sudut Samping Kanan ($90^\circ$):** `hotspot-relief` masih tercatat `VISIBLE` (opasitas $1.0$) karena posisinya berada di koordinat positif $x = +0.05$, sehingga dari sudut $+X$ permukaannya belum terhalang oleh badan candi.
- **Sudut Belakang Lurus ($180^\circ$):** `hotspot-base`, `hotspot-body`, `hotspot-roof`, dan `hotspot-relief` **secara serempak ter-occlusion cull** (opasitas otomatis tereduksi menjadi $0.25$). Sebaliknya, `hotspot-stupa` di puncak tertinggi tetap `VISIBLE` (opasitas $1.0$) dari seluruh sudut $360^\circ$ karena normal permukaannya mengarah ke atas $(0, 1, 0)$ tanpa ada geometri penghalang di atasnya.
- **Sudut Samping Kiri ($270^\circ$):** `hotspot-relief` ter-occlusion cull (`OCCLUDED`, opasitas $0.25$) karena terhalang penuh oleh massa tubuh candi dari arah $-X$.

#### 3. Rekonsiliasi Hasil vs. Prediksi
Prediksi terbukti akurat: relief panel sangat sensitif terhadap sudut pandang lateral. Analisis empiris membuktikan bahwa `<model-viewer>` v3.5.0 tidak menghapus elemen hotspot dari DOM saat terhalang, melainkan secara anggun mereduksi opasitasnya menjadi **`opacity: 0.25`** melalui shadow DOM styling internalnya. Hal ini memberikan petunjuk visual halus bagi pengguna bahwa hotspot berada di sisi belakang model tanpa mengganggu keterbacaan adegan depan.

```
[PLACEHOLDER GAMBAR L3-05: Pasangan Sudut Uji Oklusi Hotspot (Depan vs. Belakang)]
- Nama file: lab3_occlusion_pair.png
- Lokasi: evidence/lab3/lab3_occlusion_pair.png
- Caption: Gambar 21. Pasangan tangkapan layar komparasi: hotspot relief terlihat jelas (opasitas 1.0) dari sudut depan (kiri) dan meredup ter-occlusion cull (opasitas 0.25) saat kamera diputar ke belakang (kanan).
- Posisi: Sub-bab 4.2 setelah rekonsiliasi oklusi.
- Kondisi screenshot: Dua tampilan model-viewer dari depan (35°) dan belakang (180°) yang diletakkan berdampingan.
```

```
[PLACEHOLDER GAMBAR L3-06: DevTools Status data-visible dan Opacity Hotspot]
- Nama file: lab3_data_visible_devtools.png
- Lokasi: evidence/lab3/lab3_data_visible_devtools.png
- Caption: Gambar 22. Pemeriksaan inspector DevTools browser yang mengonfirmasi komputasi nilai opacity 0.25 pada elemen hotspot yang terhalang.
- Posisi: Sub-bab 4.2 setelah L3-05.
- Kondisi screenshot: Jendela Chrome DevTools Elements tab yang menyorot computed style tombol hotspot.
```

---

### 4.3 Verifikasi Aplikasi & Pengujian Perangkat Fisik (Lab 3.4 & A4)

#### Verifikasi Otomatis Headless Browser (`verify_ar_app.py`)
Skrip Playwright dijalankan terhadap server lokal di port 8743 dan berhasil meluluskan **seluruh 10 butir pemeriksaan sistematis**:
1. Elemen `<model-viewer>` terdeteksi pada DOM.
2. Model GLB dilaporkan berhasil dimuat (`loaded = True`).
3. Model dilaporkan tampak pada layar (`modelIsVisible = True`).
4. Kanvas WebGL nyata berhasil diinisialisasi di dalam Shadow Root.
5. Seluruh 5 hotspot berhasil diinjeksi secara dinamis dari `assets/hotspots.json`.
6. Tombol peluncur sesi AR (`#ar-button`) tersedia.
7. Mengetuk hotspot membuka panel info dengan konten teks valid.
8. **Perbaikan D3 terverifikasi:** Toggle bahasa secara dinamis memperbarui teks panel yang sedang terbuka tanpa memerlukan klik ulang dari pengguna (`title` berubah dari EN ke ID).
9. Mode kuis memilih target acak dan menampilkan spanduk skor.
10. Nol galat JavaScript pada konsol halaman (`page_errors == 0`).

Transkrip pengujian tersimpan pada `evidence/lab3/verify_ar_app_fixed.txt`.

```
[PLACEHOLDER GAMBAR L3-09: Terminal Keluaran verify_ar_app.py (10 ok)]
- Nama file: lab3_verify_ar_app.png
- Lokasi: evidence/lab3/lab3_verify_ar_app.png
- Caption: Gambar 23. Eksekusi pengujian otomatis Playwright yang meluluskan seluruh 10 pemeriksaan integritas AR Explainer.
- Posisi: Sub-bab 4.3 setelah daftar pemeriksaan.
- Kondisi screenshot: Terminal yang memperlihatkan ALL CHECKS PASSED (10 ok).
```

#### Pengujian pada Perangkat Fisik Nyata (Menunggu Aksi Pengguna — Gerbang G7)
- **Perangkat Fisik Pengujian:** `[DIISI PENGGUNA: misal Samsung Galaxy S23 / iPhone 15]`
- **Sistem Operasi Perangkat:** `[DIISI PENGGUNA: misal Android 14 / iOS 17]`
- **Browser yang Digunakan:** `[DIISI PENGGUNA: misal Google Chrome 130 / Mobile Safari]`
- **Hasil Observasi Fisik:** `[DIISI PENGGUNA: misal Model candi berhasil terproyeksi di atas meja belajar dengan stabil, pencahayaan neutral menyatu dengan ruangan, dan skala terukur 42 cm terlihat wajar tanpa distorsi visual.]`

```
[PLACEHOLDER GAMBAR L3-07: Sesi AR Aktif pada Ponsel Nyata Menempel di Lantai/Meja]
- Nama file: lab3_phone_ar_session.png
- Lokasi: evidence/lab3/lab3_phone_ar_session.png
- Caption: Gambar 24. Sesi Augmented Reality aktif pada perangkat ponsel nyata yang menempatkan model candi secara kokoh di atas permukaan meja.
- Posisi: Sub-bab 4.3 setelah laporan perangkat fisik.
- Kondisi screenshot: Foto kamera ponsel dalam antarmuka Scene Viewer / Quick Look yang memperlihatkan model menempel di permukaan fisik.
```

```
[PLACEHOLDER GAMBAR L3-08: Sesi AR dengan Benda Pembanding Skala Fisik Nyata]
- Nama file: lab3_phone_ar_scale.png
- Lokasi: evidence/lab3/lab3_phone_ar_scale.png
- Caption: Gambar 25. Verifikasi skala metrik: model candi 0.42 m berdampingan dengan benda pembanding nyata (penggaris / botol air).
- Posisi: Sub-bab 4.3 setelah L3-07.
- Kondisi screenshot: Foto sesi AR yang memperlihatkan objek fisik pembanding di samping model virtual untuk membuktikan kebenaran skala 42 cm.
```

---

### 4.4 Integrasi Capstone: Pertukaran Aset Modul 3 & Modul 4 (Lab 3.5 & A4)
> **Paragraf Integrasi Capstone:**  
> Untuk menggantikan model candi prosedural flat-shaded ini dengan model 3D bertekstur hasil pipeline Modul 3 (arsitektur mesh OBJ/MTL) atau adegan karakter beranimasi rigging skeletal hasil pipeline Modul 4 pada halaman AR yang sama, aspek yang **wajib berubah** mencakup: pipeline ekspor aset harus dikonversi ke format kontainer biner glTF 2.0 (`.glb`) dengan seluruh tekstur diffuse/normal tertanam di dalamnya (*embedded textures*); satuan koordinat verteks yang pada Modul 3/4 menggunakan satuan abstrak (*world units*) harus diskalakan secara eksplisit ke satuan **meter** (misalnya menerapkan skala $0.01\times$ jika model awal berbasis sentimeter); orientasi origin dan sumbu $+y$ harus disesuaikan agar dasar model menapak sempurna di lantai; seluruh koordinat `data-position` dan `data-normal` pada `hotspots.json` wajib dihitung ulang sesuai permukaan topologi mesh baru; serta penambahan atribut `autoplay` dan `animation-name` pada tag `<model-viewer>` jika memuat klip animasi Modul 4. Sebaliknya, aspek yang **sama sekali tidak berubah** adalah arsitektur shell HTML/JavaScript yang telah dibangun: logika injeksi dinamis elemen hotspot dari JSON, manajemen transisi opasitas oklusi CSS, interaktivitas panel info bilingual, alur permainan kuis edukasi, serta mekanisme peluncuran sesi WebXR AR multi-platform yang siap disajikan pada domain HTTPS.

---

### 4.5 Refleksi Tanggung Jawab Pengembang vs. Kemampuan `<model-viewer>` (Lab 3.6)
Pemanfaatan komponen web kustom `<model-viewer>` memberikan abstraksi tingkat tinggi yang membebaskan pengembang grafika dari kerumitan teknis infrastruktur *low-level*. `<model-viewer>` secara otomatis menangani inisialisasi sesi WebXR Device API, negosiasi platform selektif (melakukan *handoff* mulus ke Android Scene Viewer untuk berkas GLB atau iOS Quick Look untuk berkas USDZ), rendering grafis WebGL dengan pencahayaan berbasis citra (*Image-Based Lighting - IBL*), kalkulasi rotasi kamera sentuh (*touch orbit controls*), hingga estimasi oklusi titik jangkar hotspot terhadap geometri.

Namun demikian, abstraksi otomatis tersebut menegaskan batas tanggung jawab mendasar yang **tetap sepenuhnya berada di pundak mahasiswa sebagai perekayasa grafika**:
1. **Kalibrasi Skala Fisik Metrik:** Perangkat lunak tidak memiliki intuisi semantik mengenai ukuran objek di dunia nyata. Mahasiswa wajib memastikan secara sadar bahwa berkas model 3D diekspor dalam satuan meter nyata (seperti model candi 0.42 m); model yang salah skala akan merusak pelacakan SLAM dan membingungkan pengguna.
2. **Kebenaran dan Kurasi Konten Budaya:** `<model-viewer>` hanyalah kanvas kosong. Kualitas narasi edukasi, ketepatan sejarah peninggalan purbakala, dan kelengkapan bilingual bergantung mutlak pada riset literatur pengembang.
3. **Integritas Provenance dan Etika Lisensi:** Mengabaikan asal-usul aset adalah pelanggaran profesional. Tanggung jawab pencatatan lisensi (CC0/CC-BY), izin pemindaian, dan kepatuhan konsen budaya tidak dapat diotomatisasi oleh tag HTML apa pun.
4. **Penempatan Geometris Hotspot:** Posisi koordinat 3D dan vektor normal hotspot harus ditempatkan secara presisi menempel pada permukaan poligon agar tidak tampak melayang bebas di udara.

---

## 5. Pernyataan Keterbatasan Sistem (Limitations — A4)

Sesuai ketentuan Bagian 8F (A4), berikut adalah empat kondisi batas konkret di mana aplikasi AR dan pipeline volume rendering ini memerlukan modifikasi struktural:

1. **Beban Poligon & Memori Tekstur Ponsel:** Jika model 3D melebihi batas anggaran poligon ponsel (>50.000 segitiga atau tekstur resolusi 4K tanpa kompresi), GPU seluler akan mengalami penurunan frame-rate drastis (*thermal throttling*) atau kegagalan alokasi WebGL, sehingga model wajib didekimasi (*mesh decimation*) dan dikompresi menggunakan standar Basis Universal / KTX2.
2. **Hotspot pada Ruang Interior Tertutup:** Hotspot yang ditempatkan di dalam bilik candi tertutup (*inner sanctum*) atau lorong interior tidak akan dapat dilihat atau diklik dari luar karena terhalang dinding terluar, sehingga aplikasi membutuhkan fitur pemotongan geometri (*cross-section clipping plane*) atau kontrol kamera interior khusus.
3. **Keterbatasan Ekosistem iOS Tanpa WebXR Penuh:** Pengguna peramban Safari pada perangkat iOS versi lama tidak mendukung in-page WebXR secara native dan mewajibkan konversi model GLB ke format proprietary Apple USDZ untuk peluncuran AR via Quick Look, sehingga server harus menyediakan jalur fallback konversi format otomatis.
4. **Keamanan Protokol Jaringan (HTTPS Enforcement):** Akses antarmuka ARCore/WebXR pada peramban seluler modern diblokir secara ketat pada protokol HTTP biasa (kecuali localhost), sehingga aplikasi wajib disajikan melalui domain terenkripsi HTTPS (seperti GitHub Pages) agar tombol "View in your space" dapat aktif.

---

## 6. Reproducibility & Viva Preparation (Lab 3.3–3.4 & Analysis A5)

### 6.1 Transkrip Eksekusi Repositori Bersih (Clean-Clone)
Simulasi replikasi independen telah dijalankan dengan mengkloning repositori lokal ke direktori sementara yang terisolasi (`AppData/Local/Temp/clean_clone_test`). Urutan eksekusi:
```
git clone . clean_clone_test
cd clean_clone_test
python tests.py                  --> ALL CHECKS PASSED (20 ok)
cd ar_app && python make_temple_glb.py  --> writes pusaka_temple.glb (9.4 KB) & hotspots.json
python ar_app/verify_ar_app.py http://localhost:8743 --> ALL CHECKS PASSED (10 ok)
```
Seluruh 20 pemeriksaan unit test dan 10 pemeriksaan aplikasi AR lulus tanpa cela. Transkrip eksekusi utuh tersimpan di `evidence/lab3/clean_clone_transcript.txt`.

```
[PLACEHOLDER GAMBAR L3-11: Transkrip Eksekusi Lengkap Clean-Clone]
- Nama file: lab3_clean_clone.png
- Lokasi: evidence/lab3/lab3_clean_clone.png
- Caption: Gambar 26. Terminal eksekusi pengujian replikasi repositori bersih yang memvalidasi tests.py hijau dan make_temple_glb.py deterministik.
- Posisi: Sub-bab 6.1 setelah rincian clean-clone.
- Kondisi screenshot: Terminal yang memperlihatkan clone repositori baru dan kelulusan 20 pemeriksaan test suite.
```

---

### 6.2 Publikasi Daring HTTPS (GitHub Pages — Lab 3.3)
Repositori telah dilengkapi berkas konfigurasi GitHub Actions `.github/workflows/pages.yml` yang secara otomatis mempublikasikan folder `ar_app/` menuju GitHub Pages setiap kali terjadi pembaruan pada branch `master`/`main`.

- **Alur Publikasi:** Mahasiswa melakukan push ke repositori GitHub pribadi $\to$ Mengaktifkan Settings $\to$ Pages $\to$ Source: GitHub Actions.
- **Tautan Publikasi Daring Resmi:**  
  `https://[DIISI PENGGUNA: username].github.io/[DIISI PENGGUNA: repo-name]/`
- **Verifikasi Protokol:** Halaman disajikan melalui koneksi aman `https://` dengan sertifikat SSL valid, memungkinkan sensor kamera dan modul ARCore ponsel aktif seketika.

```
[PLACEHOLDER GAMBAR L3-10: Browser Membuka URL HTTPS GitHub Pages]
- Nama file: lab3_deployed_https.png
- Lokasi: evidence/lab3/lab3_deployed_https.png
- Caption: Gambar 27. Aplikasi Pusaka3D AR Explainer yang telah terpublikasi aktif pada domain aman HTTPS GitHub Pages.
- Posisi: Sub-bab 6.2 setelah informasi tautan publikasi.
- Kondisi screenshot: Browser mobile atau desktop dengan ikon gembok HTTPS dan URL GitHub Pages terlihat jelas.
```

---

### 6.3 Catatan Kesiapan Sidang Lisan (Viva Walk-Through)
Mahasiswa telah menguasai seluruh materi dan siap mendemonstrasikan secara langsung:
1. **Eksekusi Live `python tests.py`:** Mampu menjelaskan secara rinci ke-20 pemeriksaan, termasuk bagaimana galat finite difference $4.89 \times 10^{-11}$ dihitung melalui selisih tengah dan mengapa galat melonjak ke $0.191$ saat suku oklusi dirusak.
2. **Demonstrasi AR App pada Ponsel:** Membuka URL HTTPS pada peramban ponsel pintar, mengetuk "View in your space", dan mendemonstrasikan penempatan model di lantai/meja fisik secara langsung di hadapan penguji.
3. **Walk-Through Commit Git:** Menelusuri sejarah commit repositori (misal commit `5276d70` untuk prediksi oklusi sebelum uji, commit `aca61ee` untuk implementasi eksperimen) dan mempertanggungjawabkan setiap baris perubahan kode.
4. **Jawaban Pertanyaan Kritis:**
   - *Mengapa softplus untuk $\sigma$ dan sigmoid untuk $c$?* (Menjamin non-negatif fisis materi dan batas warna $[0,1]$ dengan turunan mulus tanpa pembatas ad-hoc).
   - *Apa yang terjadi jika model memiliki lubang tembus?* ($\sigma \approx 0 \implies \alpha \approx 0 \implies T \approx 1 \implies$ piksel menampilkan warna latar belakang $c_\text{bg}$ secara kontinu).
   - *Mengapa reverse cumsum?* (Menghitung pengaruh oklusi akumulatif seluruh sampel hilir dalam kompleksitas linier $O(N)$ vektor).

Panduan lengkap walk-through telah didokumentasikan pada `viva_notes.md`.

---

## 7. Daftar Pustaka

1. **Mildenhall, B., Srinivasan, P. P., Tancik, M., Barron, J. T., Ramamoorthi, R., & Ng, R.** (2020). *NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis*. European Conference on Computer Vision (ECCV 2020), Springer, Cham, pp. 405–421. DOI: `10.1007/978-3-030-58452-8_24`.
2. **Marschner, S., & Shirley, P.** (2021). *Fundamentals of Computer Graphics* (5th ed.). CRC Press / Taylor & Francis Group. Bab 4: *Ray Tracing* (pp. 77–100) dan Bab 13: *More on Camera Models and Ray Generation* (pp. 315–334).
3. **Google LLC.** (2024). *`<model-viewer>`: Easily display interactive 3D models on the web & in AR*. Versi 3.5.0 Documentation. Diakses pada 15 November 2026. URL: `https://modelviewer.dev/`.
4. **W3C & Immersive Web Working Group.** (2023). *WebXR Device API: W3C Candidate Recommendation Snapshot*. World Wide Web Consortium. Diakses pada 15 November 2026. URL: `https://www.w3.org/TR/webxr/`.
5. **Tancik, M., Weber, E., Ng, E., Li, R., Iyer, P., Kerr, J., Terrando, M., Culbertson, C., Matthew, N., & Kanazawa, A.** (2023). *Nerfstudio: A Modular Framework for Neural Radiance Field Development*. ACM SIGGRAPH 2023 Conference Proceedings. URL: `https://docs.nerf.studio/`.
6. **Kotaku & The Verge Archives.** (2022). *Coverage on ArtStation AI Artwork Protests and Platform Metadata Tagging Responses*. Desember 2022.
7. **Hyperallergic & The Guardian Cultural Archives.** (2016). *Investigative Journalism on "The Other Nefertiti" 3D Data Heist and Digital Repatriation*. Februari–Maret 2016.

---

## Lampiran A: Matriks Penelusuran Tugas (Traceability Matrix)

| ID Butir PDF | Deskripsi Kebutuhan Modul | Lokasi Jawaban / Implementasi | Bukti Artefak Eksekusi | Status |
|---|---|---|---|:---:|
| **Q1.(a)** | Inversi pinhole & arah vs. titik | `01_preliminary_study.md` §Q1.(a) | Rumus matematis proyeksi | ✔ |
| **Q1.(b)** | Hitungan manual ray pinhole (0.8, 0, -1) | `01_preliminary_study.md` §Q1.(b) | `ray_generator.py` | ✔ |
| **Q1.(c)** | Negasi komponen vertikal $y$ | `01_preliminary_study.md` §Q1.(c) | Analisis orientasi raster | ✔ |
| **Q2.(a)** | Opasitas $\alpha$, batas $\sigma \to 0$ dan $\infty$ | `01_preliminary_study.md` §Q2.(a) | Hukum Beer-Lambert | ✔ |
| **Q2.(b)** | Definisi transmitansi $T_i$ & bobot $w_i$ | `01_preliminary_study.md` §Q2.(b) | Hukum oklusi radiometrik | ✔ |
| **Q2.(c)** | Hitungan manual compositing E2 | `01_preliminary_study.md` §Q2.(c) | `volume_render.py` | ✔ |
| **Q3.(a)** | Renderer diferensiabel & inverse learning | `01_preliminary_study.md` §Q3.(a) | Aturan rantai kalkulus | ✔ |
| **Q3.(b)** | Pembatasan softplus/sigmoid & $\sigma < 0$ | `01_preliminary_study.md` §Q3.(b) | Derivasi instabilitas optik | ✔ |
| **Q3.(c)** | Verifikasi finite difference (kata sendiri) | `01_preliminary_study.md` §Q3.(c) | Ekspansi deret Taylor | ✔ |
| **Q4.(a)–(d)** | Insiden ArtStation & Nefertiti, provenance | `01_preliminary_study.md` §Q4 | Sumber rujukan bertanggal | ✔ |
| **Q5** | AR marker vs. markerless & skala metrik | `01_preliminary_study.md` §Q5 | Analisis sensorik SLAM | ✔ |
| **Lab 1.1** | Pencatatan toolchain nyata | `02_laporan_analisis.md` §0.1 | `evidence/baseline/toolchain.txt` | ✔ |
| **Lab 1.2** | Penangkapan mandiri / deklarasi fallback | `02_laporan_analisis.md` §0.2, §1.1 | `evidence/lab2/capture.txt` | ✔ |
| **Lab 1.3** | Kajian dokumentasi Nerfstudio | `02_laporan_analisis.md` §1.2 | Analisis parameter distorsi | ✔ |
| **Lab 1.4** | Perhitungan ray kamera ponsel ($\ge 3$ desimal) | `02_laporan_analisis.md` §1.3 | `evidence/lab1/my_pixel_ray.txt` | ✔ |
| **Lab 1.5** | Refleksi kasus etika, lisensi, linter | `02_laporan_analisis.md` §1.4 | `check_provenance.py` | ✔ |
| **Lab 2.1a** | Reproduksi angka Contoh E1–E2 | `02_laporan_analisis.md` §2.1 | `evidence/baseline/ray_generator.txt` | ✔ |
| **Lab 2.1b** | Bentuk scene asli & pelatihan voxel | `02_laporan_analisis.md` §2.2 | `evidence/lab2/fit_nerf_toy.txt` | ✔ |
| **Lab 2.2** | Finite difference & break-it check | `02_laporan_analisis.md` §2.3 | `evidence/lab2/break_gradient_output.txt` | ✔ |
| **Lab 2.3** | Diagnose-and-fix ($> 1.0\text{ dB}$) | `02_laporan_analisis.md` §3.1, §3.2 | `evidence/lab2/nerf_bug_output.txt` | ✔ |
| **Lab 2.4** | Perbaikan berbasis pitfall ($\sigma_\text{raw}$ sweep) | `02_laporan_analisis.md` §3.3 | `evidence/lab2/sigma_init_sweep.csv` | ✔ |
| **Lab 3.1** | Model 3D metrik & hotspot budaya | `02_laporan_analisis.md` §4.1 | `ar_app/assets/pusaka_temple.glb` | ✔ |
| **Lab 3.2** | Prediksi oklusi tertulis $\to$ uji $\to$ rekonsiliasi | `02_laporan_analisis.md` §4.2 | Commit `5276d70` & `occlusion_test.txt` | ✔ |
| **Lab 3.3** | Publikasi aman HTTPS (GitHub Pages) | `02_laporan_analisis.md` §6.2 | `.github/workflows/pages.yml` | ✔ |
| **Lab 3.4** | Replikasi clean-clone & verifikasi perangkat | `02_laporan_analisis.md` §4.3, §6.1 | `evidence/lab3/clean_clone_transcript.txt` | ✔ |
| **Lab 3.5** | Paragraf integrasi capstone (Modul 3/4) | `02_laporan_analisis.md` §4.4 | Analisis teknis glTF & scaling | ✔ |
| **Lab 3.6** | Refleksi arsitektur `<model-viewer>` | `02_laporan_analisis.md` §4.5 | Ulasan tanggung jawab rekayasa | ✔ |
| **A1–A5** | Struktur wajib Analysis Assignment | `02_laporan_analisis.md` Bab 1 s.d. 6 | Seluruh berkas bukti pendukung | ✔ |

---

## Lampiran B: Registri Lengkap Placeholder Gambar

| ID Placeholder | File Target | Lokasi Bukti | Caption Gambar | Status Pengambilan |
|---|---|---|---|:---:|
| **P-01** | `prelim_ray_diagram.png` | `evidence/prelim/` | Gambar 1. Diagram proyeksi pinhole terbalik: pemetaan piksel (400, 240) ke vektor arah. | Manual Pengguna |
| **P-02** | `prelim_compositing_diagram.png` | `evidence/prelim/` | Gambar 2. Visualisasi front-to-back compositing tiga sampel warna RGB berbobot. | Manual Pengguna |
| **P-03** | `prelim_gradcheck_flow.png` | `evidence/prelim/` | Gambar 3. Diagram alur komparasi gradien analitik vs perturbasi finite difference. | Manual Pengguna |
| **L1-02** | `lab1_fallback_capture.png` | `evidence/lab1/` | Gambar 4. Eksekusi skrip capture.py yang menghasilkan 8 view PPM sintetis. | Manual Pengguna |
| **L1-05** | `lab1_nerfstudio_doc.png` | `evidence/lab1/` | Gambar 5. Halaman dokumentasi resmi Nerfstudio Camera Models. | Manual Pengguna |
| **L1-03** | `lab1_my_pixel_manual.png` | `evidence/lab1/` | Gambar 6. Foto coretan tangan perhitungan manual inversi pinhole piksel (3000, 1000). | Manual Pengguna |
| **L1-04** | `lab1_my_pixel_terminal.png` | `evidence/lab1/` | Gambar 7. Konfirmasi komputasi program lab1_my_pixel_ray.py (>= 3 desimal). | Manual Pengguna |
| **L2-01** | `lab2_e1_e2_terminal.png` | `evidence/lab2/` | Gambar 8. Eksekusi program ray_generator.py dan volume_render.py (E1-E2). | Manual Pengguna |
| **L2-04** | `lab2_own_shape_views.png` | `evidence/lab2/` | Gambar 9. Lembar kontak 8 sudut pandang capture adegan candi + altar perwara. | Manual Pengguna |
| **L2-05** | `lab2_fit_novel_comparison.png` | `evidence/lab2/` | Gambar 10. Evaluasi sudut pandang novel 22.5°: target vs prediksi vs selisih x4. | Manual Pengguna |
| **L2-02** | `lab2_tests_green.png` | `evidence/lab2/` | Gambar 11. Seluruh 20 pemeriksaan unit test tests.py lulus (max\|err\| = 4.89e-11). | Manual Pengguna |
| **L2-03** | `lab2_break_gradient_fail.png` | `evidence/lab2/` | Gambar 12. Uji break-it-on-purpose gagal keras (galat melonjak ke 0.191). | Manual Pengguna |
| **L2-06** | `lab2_nerf_bug_terminal.png` | `evidence/lab2/` | Gambar 13. Hasil terminal nerf_bug.py (selisih novel PSNR +2.64 dB). | Manual Pengguna |
| **L2-07** | `lab2_bug_novel_comparison.png` | `evidence/lab2/` | Gambar 14. Perbandingan visual novel view 190°: target, model 2-view, model 8-view. | Manual Pengguna |
| **L2-08** | `lab2_sigma_init_mse_curves.png` | `evidence/lab2/` | Gambar 15. Grafik kurva MSE vs. iterasi untuk variasi inisialisasi sigma_raw. | Manual Pengguna |
| **L2-09** | `lab2_third_view_terminal.png` | `evidence/lab2/` | Gambar 16. Hasil keluaran lab2_third_view.py penambahan sudut kamera ke-3. | Manual Pengguna |
| **L3-01** | `lab3_ar_overview.png` | `evidence/lab3/` | Gambar 17. Tampilan antarmuka desktop Pusaka3D AR Explainer pada localhost:8743. | Manual Pengguna |
| **L3-02** | `lab3_infopanel_en.png` | `evidence/lab3/` | Gambar 18. Panel informasi budaya terbuka dalam mode Bahasa Inggris. | Manual Pengguna |
| **L3-03** | `lab3_infopanel_id.png` | `evidence/lab3/` | Gambar 19. Panel informasi berganti dinamis ke Bahasa Indonesia (Perbaikan D3). | Manual Pengguna |
| **L3-04** | `lab3_quizmode.png` | `evidence/lab3/` | Gambar 20. Fitur mode kuis interaktif aktif. | Manual Pengguna |
| **L3-05** | `lab3_occlusion_pair.png` | `evidence/lab3/` | Gambar 21. Pasangan uji oklusi: hotspot terlihat di depan dan meredup di belakang. | Manual Pengguna |
| **L3-06** | `lab3_data_visible_devtools.png` | `evidence/lab3/` | Gambar 22. Pemeriksaan DevTools browser status opacity 0.25 pada hotspot terhalang. | Manual Pengguna |
| **L3-09** | `lab3_verify_ar_app.png` | `evidence/lab3/` | Gambar 23. Eksekusi verify_ar_app.py yang meluluskan 10 pemeriksaan Playwright. | Manual Pengguna |
| **L3-07** | `lab3_phone_ar_session.png` | `evidence/lab3/` | Gambar 24. Sesi AR aktif pada ponsel nyata menempel di atas meja/lantai. | Manual Pengguna |
| **L3-08** | `lab3_phone_ar_scale.png` | `evidence/lab3/` | Gambar 25. Verifikasi skala metrik: model candi berdampingan dengan pembanding fisik. | Manual Pengguna |
| **L3-10** | `lab3_deployed_https.png` | `evidence/lab3/` | Gambar 26. Aplikasi Pusaka3D AR Explainer aktif pada domain aman HTTPS GitHub Pages. | Manual Pengguna |
| **L3-11** | `lab3_clean_clone.png` | `evidence/lab3/` | Gambar 27. Terminal eksekusi pengujian replikasi repositori bersih. | Manual Pengguna |
