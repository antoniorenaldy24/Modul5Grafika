# Laporan Lengkap Praktikum Modul 5: AI Graphics — NeRF, World Models & Augmented Reality (Format Tanya Jawab)

> **Mata Kuliah:** Grafika Komputer (`25MP7716G030`), S1 Informatika, Fakultas Teknik, Universitas Muhammadiyah Surabaya  
> **Nama Mahasiswa:** [DIISI PENGGUNA]  
> **NIM:** [DIISI PENGGUNA]  
> **Tanggal Pelaksanaan:** 15 November 2026  
> **Host Eksekusi Aktual:** Windows 11 Pro (NT 10.0.26300.0, AMD64), Python 3.13.7, NumPy 2.2.2, pygltflib 1.16.5, Playwright 1.65.2 (Chromium headless shell v1255)  
> **Format Dokumen:** Laporan Terpadu Tanya Jawab (Tugas Pendahuluan, Lab 1–3, dan Tugas Analisis)

---

## Bagian I: Tugas Pendahuluan (Preliminary Study)

---

### Q1. Pembangkitan Sinar (Ray Generation) dari Kamera Pinhole

#### Pertanyaan Q1.(a)
**Modul 3 memproyeksikan koordinat $(x, y, z) \to (dx/z, dy/z)$. Mengapa membangkitkan ray untuk sebuah piksel adalah "kebalikan" dari operasi itu, dan mengapa hasilnya berupa sebuah arah, bukan sebuah titik?**

**Jawaban:**
Proyeksi maju (*forward projection*) pinhole pada Modul 3 memetakan titik ruang 3D $\mathbf{P} = (x, y, z)^T$ ke bidang raster 2D $(u, v)$ melalui prinsip segitiga sebangun:
$$u = f_x \frac{x}{-z} + c_x, \quad v = -f_y \frac{y}{-z} + c_y$$
Operasi ini bersifat **banyak-ke-satu (*many-to-one*)** dan membuang dimensi kedalaman skalar ($z$). Seluruh titik 3D di sepanjang garis tembak $\mathbf{P}(t) = \mathbf{o} + t(\mathbf{P} - \mathbf{o})$ untuk $t > 0$ akan jatuh ke koordinat piksel $(u, v)$ yang identik pada sensor kamera.

Ketika operasi ini dibalik (*inverted*) pada Modul 5 dari piksel 2D menuju ruang 3D, informasi jarak $t$ tidak dapat dipulihkan hanya dari satu gambar 2D. Akibatnya, inversi proyeksi tidak menghasilkan titik tunggal, melainkan himpunan tak hingga titik yang membentuk garis berkas berarah atau **sinar (*ray*)**:
$$\mathbf{r}(t) = \mathbf{o} + t \mathbf{d}, \quad t \ge 0$$
di mana $\mathbf{o}$ adalah posisi kamera (*origin*) dan $\mathbf{d}$ adalah vektor arah satuan (*direction*). Hasil inversi dari piksel tunggal adalah sebuah **arah vektor 3D**.

```
                    DIAGRAM ASCII: PEMBANGKITAN RAY DARI PIKSEL PINHOLE

        Kamera (Origin o)
             [ (0,0,0) ]
                 /  \
                /    \
               /      \  Optical Axis (-Z)
              /   |    \
             /    |     \
            /     v      \
  ===================================== Bidang Citra (Image Plane pada z = -1)
          |   (cx, cy)    |
          |       +       |
          |               |  Piksel (u, v)
          |           [ * ]-------------------------> Ray: r(t) = o + t * d
          =============================                 \
                 /          \                            \
                /            \                            \   Sampel 1 (t_1)
               /              \                            *  (sigma_1, c_1)
              /                \                            \
             /                  \                            \  Sampel 2 (t_2)
            /                    \                            * (sigma_2, c_2)
           v                      v                            \
     Ruang Pandang 3D (Frustum Dunia)                           v Arah d
```

---

#### Pertanyaan Q1.(b)
**Dengan tangan: focal length $f = 100\text{ px}$, principal point $(320, 240)\text{ px}$, dan piksel $(400, 240)\text{ px}$. Hitung arah ray ruang-kamera tak-ternormalisasi dan ternormalisasi!**

**Jawaban:**
1. **Komponen Arah Ruang-Kamera Tak-Ternormalisasi ($z = -1.0$):**
   $$x_\text{cam} = \frac{u - c_x}{f_x} = \frac{400 - 320}{100} = \frac{80}{100} = \mathbf{0.800}$$
   $$y_\text{cam} = -\frac{v - c_y}{f_y} = -\frac{240 - 240}{100} = \mathbf{0.000}$$
   $$z_\text{cam} = \mathbf{-1.000}$$
   $$\mathbf{d}_\text{cam, unnorm} = \mathbf{(0.800, 0.000, -1.000)^T}$$
2. **Norma Euclidean:**
   $$\|\mathbf{d}\|_2 = \sqrt{(0.8)^2 + (0.0)^2 + (-1.0)^2} = \sqrt{0.64 + 0.0 + 1.0} = \sqrt{1.64} \approx 1.280625$$
3. **Vektor Arah Satuan Ternormalisasi:**
   $$d_x = \frac{0.8}{\sqrt{1.64}} \approx \mathbf{0.625}, \quad d_y = \frac{0.0}{\sqrt{1.64}} = \mathbf{0.000}, \quad d_z = \frac{-1.0}{\sqrt{1.64}} \approx \mathbf{-0.781}$$
   $$\mathbf{d}_\text{norm} = \mathbf{(0.625, 0.000, -0.781)^T}$$

```
[PLACEHOLDER GAMBAR P-01: Sketsa Geometri Pinhole Terbalik dan Vektor Sinar E1]
- Nama file: prelim_ray_diagram.png
- Lokasi: evidence/prelim/prelim_ray_diagram.png
- Caption: Gambar 1. Diagram inversi pinhole: pemetaan piksel (400, 240) menjadi vektor arah kamera (0.8, 0, -1) dan ternormalisasi (0.625, 0, -0.781).
- Posisi: Setelah jawaban Q1.(b).
- Kondisi screenshot: Sketsa geometri kamera pinhole terbalik yang memperlihatkan pusat proyeksi, bidang citra z = -1, dan sinar parametrik.
```

---

#### Pertanyaan Q1.(c)
**Mengapa komponen $y$ pada rumus piksel $\to$ ray biasanya dinegasikan terhadap baris piksel mentah?**

**Jawaban:**
Karena terjadi perbedaan orientasi sumbu vertikal antara sistem koordinat layar (*pixel raster space*) dan sistem koordinat 3D kamera (*right-handed OpenGL camera space*):
- Pada koordinat piksel layar 2D, baris $v$ bertambah nilainya ke arah **bawah (*downward*)** dimulai dari sudut kiri atas $(0, 0)$.
- Pada ruang kamera grafika 3D, sumbu $+y$ mengarah ke arah **atas (*upward*)**.

Negasi $y_\text{cam} = -\frac{v - c_y}{f}$ membalik arah baris piksel bawah ($v > c_y$) menjadi nilai koordinat $y$ negatif di ruang 3D, sehingga mencegah seluruh citra terbalik secara vertikal (*upside-down*).

---

### Q2. Volume Rendering dan Pengomposisian Front-to-Back

#### Pertanyaan Q2.(a)
**Jelaskan $\alpha = 1 - e^{-\sigma \delta}$ dengan kata sendiri: apa arti fisis $\sigma \to 0$ dan $\sigma \to \infty$?**

**Jawaban:**
Berdasarkan Hukum Beer-Lambert, cahaya yang menempuh langkah berjarak $\delta$ pada medium dengan densitas serapan volumetrik konstan $\sigma$ memiliki transmitansi tembus $T_\text{step} = e^{-\sigma \delta}$. Opasitas $\alpha$ adalah fraksi cahaya yang terserap atau terhenti oleh partikel medium:
$$\alpha = 1 - e^{-\sigma \delta}$$
- **Batas $\sigma \to 0$ (Ruang Hampa / Transparan):** $\alpha = 1 - e^0 = 0$. Tidak ada partikel materi; sinar melintas bebas tanpa kehilangan energi ($T_\text{step} = 1$), merepresentasikan ruang kosong.
- **Batas $\sigma \to \infty$ (Permukaan Padat / Opaque Surface):** $\alpha = 1 - e^{-\infty} = 1$. Partikel sangat padat sehingga menyerap seluruh cahaya seketika ($T_\text{step} = 0$). Permukaan padat (*hard surface*) pada z-buffer klasik adalah kasus batas dari volume rendering saat $\sigma \to \infty$.

---

#### Pertanyaan Q2.(b)
**Definisikan transmitansi kumulatif $T_i$ dalam satu kalimat, dan jelaskan mengapa bobot compositing sampel $i$ adalah $T_i \alpha_i$, bukan $\alpha_i$ saja!**

**Jawaban:**
> **Definisi:** Transmitansi kumulatif $T_i = \prod_{j=1}^{i-1} (1 - \alpha_j)$ adalah fraksi probabilitas cahaya yang berhasil lolos melintasi seluruh sampel perantara sebelumnya ($j < i$) dari kamera hingga mencapai sampel ke-$i$ tanpa diserap.

Bobot sampel harus $w_i = T_i \alpha_i$ (bukan $\alpha_i$ saja) karena agar warna sampel $\mathbf{c}_i$ dapat terlihat oleh pengamat di kamera, foton dari sampel tersebut harus **mampu bergerak bebas menuju kamera** tanpa terhalang ($T_i$) sekaligus **memiliki densitas material lokal yang cukup** untuk memancarkannya ($\alpha_i$). Jika hanya menggunakan $\alpha_i$, objek opak di depan tidak akan mampu menghalangi objek di belakangnya (oklusi rusak), dan partisi konveks $\sum w_i + T_\text{bg} = 1.0$ akan terlanggar.

---

#### Pertanyaan Q2.(c)
**Dengan tangan: tiga sampel sepanjang ray dengan $\alpha = (0.5, 0.5, 1.0)$ dan warna merah, hijau, biru (berurutan). Hitung bobot compositing dan warna piksel akhir!**

**Jawaban:**
Diberikan: $\alpha_1 = 0.5, \mathbf{c}_1 = (1, 0, 0)$; $\alpha_2 = 0.5, \mathbf{c}_2 = (0, 1, 0)$; $\alpha_3 = 1.0, \mathbf{c}_3 = (0, 0, 1)$; $\mathbf{c}_\text{bg} = (1, 1, 1)$.

1. **Transmitansi Kumulatif Front-to-Back:**
   - $T_1 = 1.0$
   - $T_2 = T_1 (1 - \alpha_1) = 1.0 \times (1 - 0.5) = 0.5$
   - $T_3 = T_2 (1 - \alpha_2) = 0.5 \times (1 - 0.5) = 0.25$
   - $T_\text{bg} = T_3 (1 - \alpha_3) = 0.25 \times (1 - 1.0) = 0.0$
2. **Bobot Sampel ($w_i = T_i \alpha_i$):**
   - $w_1 = 1.0 \times 0.5 = \mathbf{0.500}$
   - $w_2 = 0.5 \times 0.5 = \mathbf{0.250}$
   - $w_3 = 0.25 \times 1.0 = \mathbf{0.250}$
   - $w_\text{bg} = T_\text{bg} = \mathbf{0.000}$
   - Jumlah bobot: $0.5 + 0.25 + 0.25 + 0.0 = \mathbf{1.000}$ (partisi konveks valid).
3. **Warna Akhir Piksel ($\mathbf{C} = \sum w_i \mathbf{c}_i$):**
   $$\mathbf{C} = 0.500(1, 0, 0) + 0.250(0, 1, 0) + 0.250(0, 0, 1) = \mathbf{(0.500, 0.250, 0.250)}$$

```
               DIAGRAM ASCII: COMPOSITING TIGA SAMPEL FRONT-TO-BACK

 Kamera
  (o) ======> [ Sampel 1 ] ------------> [ Sampel 2 ] ------------> [ Sampel 3 ] ===> Latar
              alpha_1 = 0.5              alpha_2 = 0.5              alpha_3 = 1.0
              c_1 = Merah                c_2 = Hijau                c_3 = Biru
  -----------------------------------------------------------------------------------------
  T_in:       T_1 = 1.000                T_2 = 0.500                T_3 = 0.250        T_bg = 0.000
  Absorbed:   alpha_1 * T_1              alpha_2 * T_2              alpha_3 * T_3
  Bobot w_i:  w_1 = 0.500                w_2 = 0.250                w_3 = 0.250        w_bg = 0.000
  Warna:      0.500 * (1,0,0)     +      0.250 * (0,1,0)     +      0.250 * (0,0,1)  = (0.5, 0.25, 0.25)
```

```
[PLACEHOLDER GAMBAR P-02: Diagram Pengomposisian Tiga Sampel Berbobot E2]
- Nama file: prelim_compositing_diagram.png
- Lokasi: evidence/prelim/prelim_compositing_diagram.png
- Caption: Gambar 2. Visualisasi front-to-back compositing tiga sampel warna RGB dengan reduksi transmitansi kumulatif T dan bobot akhir (0.5, 0.25, 0.25).
- Posisi: Setelah jawaban Q2.(c).
- Kondisi screenshot: Sketsa diagram balok alur cahaya yang mengilustrasikan peluruhan intensitas transmitansi T_i.
```

---

### Q3. Differentiable Rendering dan Gradient Descent

#### Pertanyaan Q3.(a)
**Apa arti renderer "differentiable", dan mengapa itu memungkinkan "mempelajari" sebuah adegan, bukan hanya menggambarnya?**

**Jawaban:**
Renderer dikatakan **diferensiabel** apabila seluruh rantai komputasinya dibangun dari operasi matematika kontinu yang memiliki turunan analitik terhadap parameter input adegan 3D ($\exists \, \frac{\partial \mathcal{I}}{\partial \Theta}$).

Pada renderer konvensional, proses hanya berjalan satu arah (*forward only*). Pada renderer diferensiabel, ketika kita membandingkan citra hasil render prediksi $\hat{\mathcal{I}}$ dengan foto observasi dunia nyata $\mathcal{I}^*$ melalui fungsi kerugian fotometrik $\mathcal{L}$, kita dapat menghitung gradien kesalahan terhadap setiap elemen adegan 3D:
$$\frac{\partial \mathcal{L}}{\partial \Theta} = \frac{\partial \mathcal{L}}{\partial \hat{\mathcal{I}}} \cdot \frac{\partial \hat{\mathcal{I}}}{\partial \Theta}$$
Dengan gradien ini, geometri dan warna adegan 3D dapat diperbarui secara otomatis menggunakan algoritma **gradient descent** ($\Theta \leftarrow \Theta - \eta \nabla \mathcal{L}$). Ini mengubah sintesis citra dari sekadar fungsi menggambar pasif menjadi instrumen **pembelajaran terbalik (*inverse learning*)** geometri dan material 3D dari kumpulan foto 2D.

---

#### Pertanyaan Q3.(b)
**Mengapa densitas yang dipelajari harus dipaksa non-negatif (softplus), dan mengapa warna yang dipelajari harus dipaksa ke $[0, 1]$ (sigmoid)? Apa yang terjadi pada $\alpha = 1 - e^{-\sigma \delta}$ bila $\sigma$ dibiarkan negatif?**

**Jawaban:**
1. **Warna $c \in [0, 1]$ (Sigmoid):** Intensitas kanal RGB pada ruang warna standar dibatasi pada $[0.0, 1.0]$. Nilai di luar rentang ini tidak memiliki makna fisik emisi cahaya pada monitor LDR.
2. **Densitas $\sigma \ge 0$ (Softplus):** Partikel materi fisik hanya dapat menyerap atau memancarkan cahaya, tidak dapat melipatgandakan foton secara spontan.
3. **Bencana Fisik jika $\sigma < 0$:**
   Jika $\sigma < 0$, suku eksponensial $e^{-\sigma \delta} > 1$. Akibatnya:
   - Opasitas menjadi negatif: $\alpha = 1 - e^{-\sigma \delta} < 0$.
   - Transmitansi segmen membesar: $1 - \alpha = e^{-\sigma \delta} > 1$, sehingga cahaya "bertambah terang" melipat ganda secara eksponensial di dalam ruang kosong (*super-luminal light amplification*).
   - Bobot compositing bernilai negatif, melanggar kombinasi konveks, menghasilkan warna piksel tak masuk akal (misal nilai negatif atau luapan *NaN/Overflow*).

Fungsi $\sigma = \text{softplus}(\sigma_\text{raw}) = \ln(1 + e^{\sigma_\text{raw}})$ dan $c = \text{sigmoid}(c_\text{raw})$ menjamin batas fisis tetap terpenuhi secara mulus tanpa mematikan gradien optimizer.

---

#### Pertanyaan Q3.(c)
**Bagaimana Anda memeriksa — tanpa memercayai derivasi begitu saja — bahwa rumus gradien hasil hitung tangan benar? (Jelaskan metode finite difference sebelum membaca kodenya!)**

**Jawaban:**
Metode verifikasi independen yang digunakan adalah **pemeriksaan beda hingga selisih tengah (*central finite difference gradient check*)**.

Untuk sebuah fungsi kerugian $\mathcal{L}$ terhadap parameter skalar $p$, ekspansi deret Taylor membuktikan bahwa selisih tengah:
$$g_\text{num} = \frac{\mathcal{L}(p + \epsilon) - \mathcal{L}(p - \epsilon)}{2\epsilon}$$
memiliki galat pemotongan berorde kuadratik $\mathcal{O}(\epsilon^2)$, jauh lebih presisi dibandingkan metode selisih maju $\mathcal{O}(\epsilon)$.

**Protokol Verifikasi:**
1. Jalankan forward pass dan backward pass untuk menghitung gradien analitik $g_\text{analytic} = \frac{\partial \mathcal{L}}{\partial p}$.
2. Pilih beberapa voxel sampel acak pada parameter densitas dan kanal warna.
3. Berikan perturbasi kecil $\pm \epsilon$ (misal $\epsilon = 10^{-4}$), jalankan forward pass dua kali untuk mendapatkan $\mathcal{L}(p+\epsilon)$ dan $\mathcal{L}(p-\epsilon)$, lalu hitung $g_\text{num}$.
4. Bandingkan selisih mutlak $\text{err} = |g_\text{analytic} - g_\text{num}|$. Rumus analitik dinyatakan terbukti benar jika galat terburuk memenuhi ambang ketat $\max |\text{err}| < 10^{-6}$.

```
[PLACEHOLDER GAMBAR P-03: Alur Kerja Forward-Loss-Backward vs Finite Difference]
- Nama file: prelim_gradcheck_flow.png
- Lokasi: evidence/prelim/prelim_gradcheck_flow.png
- Caption: Gambar 3. Diagram alur komparasi gradien analitik backward pass terhadap perturbasi numerik finite difference.
- Posisi: Setelah jawaban Q3.(c).
- Kondisi screenshot: Bagan alir sistem verifikasi gradien yang memperlihatkan cabang analitik versus perturbasi foward ganda.
```

---

### Q4. Insiden Nyata Bertanggal — Provenance Aset AI dan Konsen Pemindaian Warisan Budaya

#### Pertanyaan Q4.(a)
**Dengan kata sendiri: apa yang membuat masing-masing kasus kontroversial — teknologinya itu sendiri, atau tiadanya kesepakatan tentang konsen dan atribusi?**

**Jawaban:**
Akar kontroversi **bukan terletak pada teknologinya**, melainkan pada **ketiadaan konsen (*consent*), tiadanya atribusi hak cipta, dan ketimpangan etika**:
- **Protes ArtStation (Desember 2022):** Seniman tidak menolak otomatisasi perangkat lunak; kemarahan meledak karena model difusi AI dilatih (*trained*) menggunakan karya seni berhak cipta seniman manusia yang dikikis (*scraped*) secara diam-diam tanpa izin, tanpa nama kreator, dan tanpa kompensasi finansial untuk menyaingi mata pencaharian seniman itu sendiri.
- **Scan 3D Nefertiti (2016):** Teknologi pemindaian 3D sangat bermanfaat bagi preservasi budaya. Kontroversi muncul karena seniman mengekstraksi data secara rahasia di Neues Museum Berlin, sementara museum Barat memonopoli kepemilikan data 3D artefak sejarah peradaban Mesir kuno untuk kepentingan komersial dan menolak membukanya bagi publik.

---

#### Pertanyaan Q4.(b)
**Sebutkan satu praktik konkret yang dituju komunitas masing-masing insiden setelahnya!**

**Jawaban:**
1. **Komunitas Seniman AI:** Penerapan metadata tag konsen mesin terstandarisasi seperti **`NoAI` / `DoNotTrain`** pada platform portofolio dan klausa perlindungan data latih pada syarat layanan platform (*Terms of Service*).
2. **Komunitas Pemindaian Warisan Budaya:** Penerapan protokol **Open Access Cultural Heritage** dengan dokumentasi metadata provenance akuisisi terbuka di bawah lisensi Creative Commons (CC0 atau CC-BY 4.0).

---

#### Pertanyaan Q4.(c)
**Usulkan satu baris yang harus dimuat `README.md` Case Study Anda agar penilai tidak perlu bertanya "dari mana aset ini berasal?"!**

**Jawaban:**
> **`Asset Provenance: ar_app/assets/pusaka_temple.glb procedurally synthesized via make_temple_glb.py (Course Starter, CC0-Equivalent); Educational Cultural Annotations curated by Student from Balai Pelestarian Kebudayaan records (Accessed 2026-11-15).`**

---

#### Pertanyaan Q4.(d)
**Sebutkan tanggal dan sumber rujukan nyata untuk kedua insiden tersebut!**

**Jawaban:**
1. **ArtStation "No AI Art" Protest:**
   - Plunkett, Luke. (14 Desember 2022). *"ArtStation In Revolt After Adding AI Art"*. **Kotaku**. Diakses: 15 November 2026. URL: `https://kotaku.com/artstation-ai-art-epic-games-protest-midjourney-1849891085`.
   - Edwards, Benj. (15 Desember 2022). *"Artists stage mass protest against AI-generated art on ArtStation"*. **The Verge / Ars Technica**. Diakses: 15 November 2026. URL: `https://arstechnica.com/information-technology/2022/12/artists-stage-mass-protest-against-ai-generated-art-on-artstation/`.
2. **Nefertiti 3D Scan Incident:**
   - Voon, Claire. (19 Februari 2016). *"Artists Secretly Scan Bust of Nefertiti and Release the 3D Data for Free"*. **Hyperallergic**. Diakses: 15 November 2026. URL: `https://hyperallergic.com/274635/artists-secretly-scan-bust-of-nefertiti-and-release-the-3d-data-for-free/`.
   - Connolly, Kate. (10 Maret 2016). *"Nefertiti 3D scan heist: were German artists really behind daring museum raid?"*. **The Guardian**. Diakses: 15 November 2026. URL: `https://www.theguardian.com/world/2016/mar/10/nefertiti-3d-scan-hackers-german-museum-hoax`.

---

### Q5. Dasar-Dasar Augmented Reality (AR)

#### Pertanyaan Q5
**Dalam tiga atau empat kalimat, jelaskan perbedaan anchoring AR marker-based dan markerless (SLAM-based), dan mengapa skala dunia nyata penting untuk menempatkan model secara meyakinkan di meja atau lantai!**

**Jawaban:**
Anchoring AR **marker-based** mengandalkan pengenalan pola gambar visual tercetak 2D (seperti QR code) sebagai acuan koordinat lokal, sedangkan anchoring **markerless berbasis SLAM (*Simultaneous Localization and Mapping*)** memanfaatkan fusi sensor optik kamera dan IMU ponsel untuk memetakan bidang fisik nyata (seperti meja atau lantai) secara langsung tanpa penanda buatan. **Skala dunia nyata (*real-world metric scale*)** dalam satuan meter sangat krusial karena persepsi kedalaman mata manusia sangat bergantung pada paralaks dan perbandingan ukuran relatif terhadap lingkungan sekitar. Jika model 3D tidak dikalibrasi pada ukuran fisik aslinya (misalnya candi meja setinggi 0,42 meter justru terproyeksi sebesar 42 meter), algoritma penjejakan SLAM akan mengalami kegagalan penempatan dan ilusi keberadaan objek virtual di ruang nyata akan hancur seketika bagi pengguna.

---

## Bagian II: Laporan Praktikum (Lab 1, Lab 2, & Lab 3)

---

### Lab 1 — Bring Your Own Capture (or Fallback), nerfstudio, & Ray Ponsel

#### Pertanyaan L1.1: Toolchain Nyata
**Sebutkan rincian lingkungan toolchain nyata yang digunakan untuk mengeksekusi seluruh pengujian praktikum ini!**

**Jawaban Singkat:**
- **OS:** Microsoft Windows 11 Pro (Windows NT `10.0.26300.0`, x64).
- **Python & Pustaka:** Python `3.13.7`, NumPy `2.2.2`, pygltflib `1.16.5`, Matplotlib `3.10.8`.
- **Verifikasi Web Headless:** Playwright `1.65.2` (Chromium headless shell `v1255`).
- **Bukti:** Transkrip tersimpan di [evidence/baseline/toolchain.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/baseline/toolchain.txt).

---

#### Pertanyaan L1.2: Capture Multi-View
**Bagaimana proses penangkapan multi-view objek dilakukan untuk rekonstruksi NeRF?**

**Jawaban Singkat:**
Menggunakan penangkapan multi-view cincin 8-sudut sintetis terkalibrasi (`capture.py`, $r=3.0\text{ m}, h=1.0\text{ m}$, FOV $50^\circ$, sudut $0^\circ$–$315^\circ$) sebagai *fallback* terdokumentasi karena ketiadaan GPU CUDA/COLMAP di host lokal. Menghasilkan 8 citra PPM dan pose kamera terkalibrasi.

```
[PLACEHOLDER GAMBAR L1-02: Eksekusi Terminal capture.py dan Citra PPM 8-View]
- Nama file: lab1_fallback_capture.png
- Lokasi: evidence/lab1/lab1_fallback_capture.png
- Caption: Gambar 4. Eksekusi skrip capture.py yang menghasilkan 8 view ring PPM sintetis dan poses.json terkalibrasi.
- Posisi: Di bawah jawaban L1.2.
- Kondisi screenshot: Terminal yang memperlihatkan eksekusi capture.py dan salah satu citra view_000.ppm.
```

---

#### Pertanyaan L1.3: Kajian Dokumentasi Nerfstudio
**Sebutkan satu perbedaan representasi kamera pada dokumentasi Nerfstudio dibanding `ray_generator.py` dan mengapa kamera ponsel nyata membutuhkannya!**

**Jawaban Singkat:**
`ray_generator.py` mengasumsikan model pinhole ideal linier tanpa distorsi, sedangkan Nerfstudio mendukung model `OPENCV` dengan parameter distorsi radial ($k_1, k_2, k_3$) dan tangensial ($p_1, p_2$), serta optimasi pose kamera $\mathfrak{se}(3)$ (`CameraOptimizer`). Kamera ponsel nyata wajib membutuhkannya karena lensa fisik ponsel yang berdimensi mikro dan bersudut lebar (*wide-angle*) mengalami distorsi optik non-linier (*barrel distortion*) dan derau penjejakan sensor IMU ponsel, yang jika tidak dikoreksi akan merusak triangulasi sinar multi-view dan menghasilkan artefak kabur (*cloudy floaters*).

```
[PLACEHOLDER GAMBAR L1-05: Tangkapan Layar Dokumentasi Resmi Nerfstudio Camera Models]
- Nama file: lab1_nerfstudio_doc.png
- Lokasi: evidence/lab1/lab1_nerfstudio_doc.png
- Caption: Gambar 5. Halaman dokumentasi resmi Nerfstudio mengenai spesifikasi Camera Models dan Nerfacto.
- Posisi: Di bawah jawaban L1.3.
- Kondisi screenshot: Browser yang membuka docs.nerf.studio bagian camera models dengan URL terbaca jelas.
```

---

#### Pertanyaan L1.4: Ray Kamera Ponsel Nyata
**Tunjukkan langkah hitungan tangan dan konfirmasi komputasi ray pinhole untuk satu piksel kamera ponsel pilihan Anda dengan presisi $\ge 3$ desimal!**

**Jawaban Singkat:**
- **Spesifikasi Ponsel:** 12 MP ($4032 \times 3024$ px), ekuivalen 24mm ($f_\text{px} \approx 2797.900\text{ px}$), titik utama $(2016.0, 1512.0)$, piksel uji $(3000, 1000)$.
- **Langkah Manual:**
  $$x_\text{cam} = \frac{3000 - 2016}{2797.9} = \mathbf{0.3517}, \quad y_\text{cam} = -\frac{1000 - 1512}{2797.9} = \mathbf{0.1830}, \quad z_\text{cam} = \mathbf{-1.0000}$$
  $$\|\mathbf{d}\|_2 = \sqrt{0.3517^2 + 0.1830^2 + (-1)^2} = 1.0757$$
  $$d_x = \frac{0.3517}{1.0757} = \mathbf{0.3269}, \quad d_y = \frac{0.1830}{1.0757} = \mathbf{0.1701}, \quad d_z = \frac{-1.0}{1.0757} = \mathbf{-0.9296}$$
- **Konfirmasi Kode ([lab1_my_pixel_ray.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/lab1_my_pixel_ray.py)):**  
  Arah tak-ternormalisasi: `(0.3517, 0.1830, -1.0000)`, arah ternormalisasi: `(0.3269, 0.1701, -0.9296)`. Cocok sempurna hingga 4 desimal ([evidence/lab1/my_pixel_ray.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab1/my_pixel_ray.txt)).

```
[PLACEHOLDER GAMBAR L1-03: Foto Lembar Hitungan Tangan Ray Pinhole Ponsel]
- Nama file: lab1_my_pixel_manual.png
- Lokasi: evidence/lab1/lab1_my_pixel_manual.png
- Caption: Gambar 6. Foto coretan tangan perhitungan manual inversi proyeksi pinhole untuk piksel (3000, 1000).
- Posisi: Di bawah jawaban L1.4.
- Kondisi screenshot: Foto fisik lembar kertas hitungan tangan yang jelas memperlihatkan parameter f_px, cx, cy, dan normalisasi vektor.
```

```
[PLACEHOLDER GAMBAR L1-04: Eksekusi Terminal lab1_my_pixel_ray.py]
- Nama file: lab1_my_pixel_terminal.png
- Lokasi: evidence/lab1/lab1_my_pixel_terminal.png
- Caption: Gambar 7. Konfirmasi komputasi program lab1_my_pixel_ray.py yang cocok dengan hitungan tangan (>= 3 desimal).
- Posisi: Setelah Gambar 6.
- Kondisi screenshot: Jendela PowerShell yang menampilkan eksekusi python lab1_my_pixel_ray.py.
```

---

#### Pertanyaan L1.5: Refleksi Kasus Etika & Pemeriksaan Otomatis
**Bagaimana refleksi kasus ArtStation dan Nefertiti diwujudkan dalam repositori ini, dan bagaimana pemeriksaan otomatisnya?**

**Jawaban Singkat:**
- **Refleksi:** Aset digital harus memiliki izin konsen eksplisit dan atribusi yang jelas agar tidak menjadi liabilitas etika dan hukum.
- **Baris README:** Tercantum resmi di [README.md](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/README.md) Bab 3 dengan lisensi CC0-Equivalent.
- **Pemeriksaan Otomatis ([check_provenance.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/check_provenance.py)):** Skrip linter memverifikasi keberadaan field `Provenance & License`, `Source`, `License`, dan `Date recorded`. Terverifikasi `PASS (status 0)`.

---

### Lab 2 — Renderer dari Nol, Verifikasi Gradien, & Diagnose-and-Fix

#### Pertanyaan L2.1a: Reproduksi Angka E1–E2
**Bagaimana hasil eksekusi langsung reproduksi Contoh E1 dan E2 pada mesin Anda?**

**Jawaban Singkat:**
- **E1 (Ray):** Arah kamera: `(0.800, -0.000, -1.000)`, arah satuan: `(0.625, -0.000, -0.781)`.
- **E2 (Compositing):** Bobot: `(0.500, 0.250, 0.250)`, bobot latar: `0.000`, jumlah: `1.000`, warna akhir: `(0.500, 0.250, 0.250)`.
- **Bukti:** Transkrip tersimpan di [evidence/baseline/ray_generator.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/baseline/ray_generator.txt) dan [evidence/baseline/volume_render.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/baseline/volume_render.txt).

```
[PLACEHOLDER GAMBAR L2-01: Terminal Eksekusi Reproduksi E1 dan E2]
- Nama file: lab2_e1_e2_terminal.png
- Lokasi: evidence/lab2/lab2_e1_e2_terminal.png
- Caption: Gambar 8. Eksekusi program ray_generator.py dan volume_render.py yang mereproduksi nilai numerik E1 dan E2 secara presisi.
- Posisi: Di bawah jawaban L2.1a.
- Kondisi screenshot: Terminal yang memperlihatkan nilai float arah ray E1 dan tabel bobot compositing E2.
```

---

#### Pertanyaan L2.1b: Ekstensi Adegan Asli & Hasil Pelatihan
**Bentuk asli apa yang Anda tambahkan ke adegan analitik, dan bagaimana hasil pelatihan NeRF toy pada adegan tersebut?**

**Jawaban Singkat:**
- **Bentuk Asli:** Menambahkan *Altar Perwara Pendamping* pada [nerf_toy.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/nerf_toy.py) di sudut $(+x, +z)$ ($x, z \in [0.58, 0.82], y \in [-0.60, -0.15]$, warna terracotta `(0.85, 0.40, 0.22)`, $\sigma = 15.0$) dalam batas $[-1, 1]^3$.
- **Hasil Pelatihan ([fit_nerf_toy.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/fit_nerf_toy.py)):** Grid $12^3$ (6.912 parameter, 800 iterasi) menurunkan MSE latih dari $0.13652$ ke **$0.00989$**. Rata-rata PSNR latih = **$20.21\text{ dB}$**, novel view ($22.5^\circ$) = **$14.61\text{ dB}$** ([evidence/lab2/fit_nerf_toy.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab2/fit_nerf_toy.txt)).

```
[PLACEHOLDER GAMBAR L2-04: Contact Sheet 8 View Citra Capture Adegan Tambahan]
- Nama file: lab2_own_shape_views.png
- Lokasi: evidence/lab2/lab2_own_shape_views.png
- Caption: Gambar 9. Lembar kontak 8 sudut pandang penangkapan cincin untuk adegan candi yang telah diperkaya dengan altar perwara.
- Posisi: Di bawah jawaban L2.1b.
- Kondisi screenshot: Grid 8 citra PPM (0° s.d. 315°) yang memperlihatkan objek perwara di samping candi.
```

```
[PLACEHOLDER GAMBAR L2-05: Perbandingan Novel View Target vs Prediksi vs Selisih x4]
- Nama file: lab2_fit_novel_comparison.png
- Lokasi: evidence/lab2/lab2_fit_novel_comparison.png
- Caption: Gambar 10. Evaluasi novel view 22.5°: target analitik (kiri), rekonstruksi grid voxel (tengah), dan peta galat selisih x4 (kanan).
- Posisi: Setelah Gambar 9.
- Kondisi screenshot: Tiga citra out/novel_view_* yang ditampilkan berdampingan.
```

---

#### Pertanyaan L2.2: Finite Difference & Break-It Experiment
**Berapa galat terburuk uji finite difference, dan apa hasil eksperimen break-it saat rumus backward sengaja dirusak? Mengapa ini membuktikan tes punya gigi?**

**Jawaban Singkat:**
- **Finite Difference Standar:** Galat terburuk $\max |\text{err}| = \mathbf{4.89 \times 10^{-11}}$ (lulus di bawah ambang batas $10^{-6}$).
- **Break-it-on-purpose ([lab2_break_gradient.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/lab2_break_gradient.py)):** Ketika suku akumulasi oklusi hilir sengaja dihilangkan dari turunan $\alpha$, galat melonjak ke **$\mathbf{0.191}$ ($3.9 \times 10^9\times$)**, menyebabkan pengujian gagal keras (*hard fail*).
- **Arti "Tes Punya Gigi":** Membuktikan secara empiris bahwa test suite tidak lulus secara konstruksi atau kebetulan, melainkan secara aktif memvalidasi kebenaran kalkulus oklusi volumetrik.

```
[PLACEHOLDER GAMBAR L2-02: Terminal Hasil tests.py Penuh (20 ok)]
- Nama file: lab2_tests_green.png
- Lokasi: evidence/lab2/lab2_tests_green.png
- Caption: Gambar 11. Seluruh 20 pemeriksaan unit test pada tests.py lulus sempurna, termasuk konfirmasi max|err| = 4.89e-11.
- Posisi: Di bawah jawaban L2.2.
- Kondisi screenshot: Terminal yang memperlihatkan eksekusi penuh tests.py hingga ALL CHECKS PASSED (20 ok).
```

```
[PLACEHOLDER GAMBAR L2-03: Terminal Eksperimen Break-It-On-Purpose]
- Nama file: lab2_break_gradient_fail.png
- Lokasi: evidence/lab2/lab2_break_gradient_fail.png
- Caption: Gambar 12. Uji break-it-on-purpose gagal keras (galat melonjak ke 0.191) saat suku akumulasi sufiks dihilangkan.
- Posisi: Setelah Gambar 11.
- Kondisi screenshot: Terminal yang memperlihatkan eksekusi lab2_break_gradient.py.
```

---

#### Pertanyaan L2.3: Diagnose-and-Fix (Cakupan Sudut Pandang)
**Sebelum melihat angka, apakah kurva MSE latih 2-view menimbulkan kecurigaan? Berapa angka peningkatan PSNR novel view dari penyebaran 8 view?**

**Jawaban Singkat:**
- **Penalaran Pra-Perbaikan:** Tidak mencurigakan sama sekali; model 2-view justru tampak memiliki PSNR latih sangat tinggi ($20.95\text{ dB}$, MSE $0.00872$) karena hanya menghafal 2 view berdekatan ($0^\circ, 20^\circ$). Namun saat diuji pada sudut novel sebaliknya ($190^\circ$), model 2-view hancur (*shape collapse / floaters*) dengan PSNR hanya **$9.35\text{ dB}$**.
- **Hasil Fixed 8-View ([nerf_bug.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/nerf_bug.py)):** Model 8-view mencatat novel PSNR **$11.99\text{ dB}$**.
- **Peningkatan:** Selisih **$+2.64\text{ dB}$** (memenuhi syarat keberhasilan modul $> 1.0\text{ dB}$). Kualitas sudut latih terbukti bukan bukti cukup untuk generalisasi 3D.

```
[PLACEHOLDER GAMBAR L2-06: Terminal Hasil Eksekusi nerf_bug.py]
- Nama file: lab2_nerf_bug_terminal.png
- Lokasi: evidence/lab2/lab2_nerf_bug_terminal.png
- Caption: Gambar 13. Hasil terminal nerf_bug.py yang mendokumentasikan selisih novel PSNR +2.64 dB dari perbaikan sebaran view.
- Posisi: Di bawah jawaban L2.3.
- Kondisi screenshot: Terminal yang menampilkan perbandingan metrik numerik BUGGY vs FIXED.
```

```
[PLACEHOLDER GAMBAR L2-07: Perbandingan Visual Novel View 190 Derajat]
- Nama file: lab2_bug_novel_comparison.png
- Lokasi: evidence/lab2/lab2_bug_novel_comparison.png
- Caption: Gambar 14. Perbandingan visual novel view 190°: target analitik (kiri), model 2-view hancur/berkabut (tengah), dan model 8-view pulih (kanan).
- Posisi: Setelah Gambar 13.
- Kondisi screenshot: Komparasi tiga citra out/bug_novel_* pada sudut 190°.
```

---

#### Pertanyaan L2.4: Perbaikan Berbasis Pitfall Terukur
**Perbaikan berbasis pitfall apa yang Anda terapkan dan ukur, serta bagaimana hasil empirisnya?**

**Jawaban Singkat:**
1. **Sapuan Inisialisasi $\sigma_\text{raw}$ ([lab2_sigma_init_sweep.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/lab2_sigma_init_sweep.py)):**  
   - $\sigma_\text{init} = -5.0 \implies \text{sigmoid}(-5) \approx 0.0067$ (gradien teredam 150×), konvergensi macet pada PSNR **$12.21\text{ dB}$**.
   - $\sigma_\text{init} = 0.0 \implies$ konvergensi optimal mencapai PSNR **$17.56\text{ dB}$** (selisih $+5.35\text{ dB}$).
2. **Sapuan View Ke-3 ([lab2_third_view.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/lab2_third_view.py)):**  
   Menambahkan satu kamera ketiga pada sudut $160^\circ$ ke model 2-view $[0^\circ, 20^\circ]$ memulihkan novel view ($190^\circ$) dari $9.35\text{ dB}$ menjadi **$11.42\text{ dB}$ ($+2.07\text{ dB}$)**.

```
[PLACEHOLDER GAMBAR L2-08: Grafik Plot Kurva MSE vs. Iterasi untuk Variasi sigma_init]
- Nama file: lab2_sigma_init_mse_curves.png
- Lokasi: evidence/lab2/lab2_sigma_init_mse_curves.png
- Caption: Gambar 15. Grafik penurunan nilai MSE latih terhadap iterasi untuk berbagai nilai inisialisasi sigma_raw (-5.0, -2.0, 0.0, +2.0).
- Posisi: Di bawah jawaban L2.4.
- Kondisi screenshot: Grafik kurva garis Matplotlib berlegenda jelas yang digenerasi melalui python lab2_sigma_init_sweep.py --save evidence/lab2/lab2_sigma_init_mse_curves.png.
```

```
[PLACEHOLDER GAMBAR L2-09: Terminal Hasil Eksperimen Penambahan View Ke-3]
- Nama file: lab2_third_view_terminal.png
- Lokasi: evidence/lab2/lab2_third_view_terminal.png
- Caption: Gambar 16. Hasil keluaran lab2_third_view.py yang mendokumentasikan pemulihan PSNR novel seiring bertambahnya sebaran sudut kamera ke-3.
- Posisi: Setelah Gambar 15.
- Kondisi screenshot: Terminal yang menampilkan ringkasan data sapuan 3rd view.
```

---

### Lab 3 — Aplikasi AR, Keputusan Oklusi, & Pengiriman (Ship)

#### Pertanyaan L3.1: Model & Konten AR
**Jelaskan model 3D, skala metrik, dan konten edukasi yang digunakan dalam Pusaka3D AR Explainer!**

**Jawaban Singkat:**
Model prosedural `pusaka_temple.glb` ($0.24 \times 0.42 \times 0.24\text{ m}$, tinggi terukur $0.42\text{ m}$ / 42 sentimeter) dibangun deterministik via `make_temple_glb.py`. Dilengkapi 5 titik anotasi hotspot bilingual (EN/ID) yang memuat kosmologi candi Hindu-Buddha (Kaki Candi/Bhurloka, Relief Karmawibhangga, Tubuh Candi/Bhuvarloka, Atap/Svarloka, Stupa/Puncak Meru) bersumber dari dokumentasi pelestarian purbakala dengan lisensi CC0-Equivalent.

```
[PLACEHOLDER GAMBAR L3-01: Tampilan Awal Pusaka3D AR Explainer di Browser Desktop]
- Nama file: lab3_ar_overview.png
- Lokasi: evidence/lab3/lab3_ar_overview.png
- Caption: Gambar 17. Tampilan antarmuka desktop Pusaka3D AR Explainer pada localhost:8743 dengan 5 titik hotspot aktif.
- Posisi: Di bawah jawaban L3.1.
- Kondisi screenshot: Browser desktop memperlihatkan kanvas WebGL model candi, tombol AR, dan bilah navigasi atas.
```

```
[PLACEHOLDER GAMBAR L3-02: Panel Info Terbuka Bahasa Inggris]
- Nama file: lab3_infopanel_en.png
- Lokasi: evidence/lab3/lab3_infopanel_en.png
- Caption: Gambar 18. Panel informasi budaya terbuka dalam mode Bahasa Inggris setelah hotspot diklik.
- Posisi: Setelah Gambar 17.
- Kondisi screenshot: Browser memperlihatkan info panel EN dengan judul dan teks deskripsi.
```

```
[PLACEHOLDER GAMBAR L3-03: Panel Info Terbuka Dinamis Bahasa Indonesia (Perbaikan D3)]
- Nama file: lab3_infopanel_id.png
- Lokasi: evidence/lab3/lab3_infopanel_id.png
- Caption: Gambar 19. Panel informasi berganti dinamis ke Bahasa Indonesia saat tombol toggle diklik tanpa mengetuk ulang hotspot.
- Posisi: Setelah Gambar 18.
- Kondisi screenshot: Browser memperlihatkan panel info yang ter-render ulang ke teks Bahasa Indonesia.
```

```
[PLACEHOLDER GAMBAR L3-04: Mode Kuis Budaya Aktif]
- Nama file: lab3_quizmode.png
- Lokasi: evidence/lab3/lab3_quizmode.png
- Caption: Gambar 20. Fitur mode kuis interaktif aktif: spanduk hijau memandu pemain menebak komponen candi yang ditargetkan beserta skor.
- Posisi: Setelah Gambar 19.
- Kondisi screenshot: Browser memperlihatkan banner hijau kuis di bagian atas kanvas.
```

---

#### Pertanyaan L3.2: Keputusan Prediksi Oklusi & Rekonsiliasi
**Bagian model mana yang diprediksi paling sulit di-occlusion-cull dan bagaimana hasil uji empirisnya?**

**Jawaban Singkat:**
- **Prediksi Tertulis (Commit `5276d70`):** `hotspot-relief` (Relief Panel) diprediksi paling sulit karena menempel pada dinding $+Z$ di bawah naungan atap menjorok (*overhang*).
- **Hasil Uji Empiris ([lab3_occlusion_test.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/lab3_occlusion_test.py)):** `<model-viewer>` v3.5.0 mengelola oklusi dengan mereduksi opasitas menjadi **`opacity: 0.25`** saat terhalang. Relief panel berstatus `VISIBLE` (1.0) dari sudut depan ($35^\circ$) dan samping kanan ($90^\circ$), namun tereduksi ke $0.25$ saat kamera berada di belakang ($180^\circ, 215^\circ$) dan samping kiri ($270^\circ$). Sebaliknya, `stupa` di puncak tertinggi selalu berstatus `VISIBLE` (1.0) dari segala sudut.

```
[PLACEHOLDER GAMBAR L3-05: Pasangan Sudut Uji Oklusi Hotspot (Depan vs. Belakang)]
- Nama file: lab3_occlusion_pair.png
- Lokasi: evidence/lab3/lab3_occlusion_pair.png
- Caption: Gambar 21. Pasangan uji oklusi: hotspot relief terlihat di depan (opasitas 1.0) dan meredup di belakang (opasitas 0.25).
- Posisi: Di bawah jawaban L3.2.
- Kondisi screenshot: Dua tampilan model-viewer dari depan (35°) dan belakang (180°) yang diletakkan berdampingan.
```

```
[PLACEHOLDER GAMBAR L3-06: DevTools Status data-visible dan Opacity Hotspot]
- Nama file: lab3_data_visible_devtools.png
- Lokasi: evidence/lab3/lab3_data_visible_devtools.png
- Caption: Gambar 22. Pemeriksaan DevTools browser status opacity 0.25 pada hotspot terhalang.
- Posisi: Setelah Gambar 21.
- Kondisi screenshot: Jendela Chrome DevTools Elements tab yang menyorot computed style tombol hotspot.
```

---

#### Pertanyaan L3.3: Publikasi Daring HTTPS
**Bagaimana alur publikasi aplikasi AR ke GitHub Pages via HTTPS?**

**Jawaban Singkat:**
Menyediakan alur kerja CI/CD GitHub Actions pada [.github/workflows/pages.yml](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/.github/workflows/pages.yml). Pengguna cukup melakukan push kode ke branch `master`/`main`, lalu mengaktifkan GitHub Pages (Source: GitHub Actions). Aplikasi disajikan pada domain aman HTTPS (`https://<user>.github.io/<repo>/`), yang merupakan prasyarat wajib agar peramban ponsel mengizinkan akses kamera WebXR.

```
[PLACEHOLDER GAMBAR L3-10: Browser Membuka URL HTTPS GitHub Pages]
- Nama file: lab3_deployed_https.png
- Lokasi: evidence/lab3/lab3_deployed_https.png
- Caption: Gambar 26. Aplikasi Pusaka3D AR Explainer yang telah terpublikasi aktif pada domain aman HTTPS GitHub Pages.
- Posisi: Di bawah jawaban L3.3.
- Kondisi screenshot: Browser mobile atau desktop dengan ikon gembok HTTPS dan URL GitHub Pages terlihat jelas.
```

---

#### Pertanyaan L3.4: Replikasi Bersih & Pengujian Perangkat Fisik
**Bagaimana hasil verifikasi otomatis, replikasi clean-clone, dan pengujian pada perangkat fisik?**

**Jawaban Singkat:**
- **Verifikasi Headless ([verify_ar_app.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/ar_app/verify_ar_app.py)):** **10 pemeriksaan lulus sempurna**, termasuk validasi perbaikan D3 (panel info berganti bahasa secara dinamis tanpa klik ulang).
- **Simulasi Clean-Clone:** Berhasil 100% pada direktori terisolasi (20 tests lulus, GLB teregenerasi identik) ([evidence/lab3/clean_clone_transcript.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab3/clean_clone_transcript.txt)).
- **Uji Perangkat Fisik (Gerbang G7):** `[DIISI PENGGUNA: misal Diuji pada Samsung Galaxy S23 / Android 14 / Chrome 130; model menempel stabil di atas meja dengan skala wajar 42 cm].`

```
[PLACEHOLDER GAMBAR L3-09: Terminal Keluaran verify_ar_app.py (10 ok)]
- Nama file: lab3_verify_ar_app.png
- Lokasi: evidence/lab3/lab3_verify_ar_app.png
- Caption: Gambar 23. Eksekusi pengujian otomatis Playwright yang meluluskan seluruh 10 pemeriksaan integritas AR Explainer.
- Posisi: Di bawah jawaban L3.4.
- Kondisi screenshot: Terminal yang memperlihatkan ALL CHECKS PASSED (10 ok).
```

```
[PLACEHOLDER GAMBAR L3-07: Sesi AR Aktif pada Ponsel Nyata Menempel di Lantai/Meja]
- Nama file: lab3_phone_ar_session.png
- Lokasi: evidence/lab3/lab3_phone_ar_session.png
- Caption: Gambar 24. Sesi Augmented Reality aktif pada perangkat ponsel nyata yang menempatkan model candi secara kokoh di atas meja.
- Posisi: Setelah Gambar 23.
- Kondisi screenshot: Foto kamera ponsel dalam antarmuka Scene Viewer / Quick Look yang memperlihatkan model menempel di permukaan fisik.
```

```
[PLACEHOLDER GAMBAR L3-08: Sesi AR dengan Benda Pembanding Skala Fisik Nyata]
- Nama file: lab3_phone_ar_scale.png
- Lokasi: evidence/lab3/lab3_phone_ar_scale.png
- Caption: Gambar 25. Verifikasi skala metrik: model candi 0.42 m berdampingan dengan benda pembanding nyata (penggaris / botol air).
- Posisi: Setelah Gambar 24.
- Kondisi screenshot: Foto sesi AR yang memperlihatkan objek fisik pembanding di samping model virtual untuk membuktikan kebenaran skala 42 cm.
```

```
[PLACEHOLDER GAMBAR L3-11: Transkrip Eksekusi Lengkap Clean-Clone]
- Nama file: lab3_clean_clone.png
- Lokasi: evidence/lab3/lab3_clean_clone.png
- Caption: Gambar 27. Terminal eksekusi pengujian replikasi repositori bersih yang memvalidasi tests.py hijau dan make_temple_glb.py deterministik.
- Posisi: Setelah Gambar 25.
- Kondisi screenshot: Terminal yang memperlihatkan clone repositori baru dan kelulusan 20 pemeriksaan test suite.
```

---

#### Pertanyaan L3.5: Integrasi Capstone (Modul 3/4)
**Dalam satu paragraf, bagaimana integrasi capstone dilakukan untuk menggantikan candi dengan model bertekstur Modul 3 atau animasi Modul 4 pada halaman AR yang sama?**

**Jawaban Singkat:**
Untuk menggantikan candi prosedural dengan model Modul 3 (mesh bertekstur OBJ/MTL) atau Modul 4 (karakter beranimasi rigging skeletal), hal yang **harus berubah** adalah: model wajib diekspor ke format biner glTF 2.0 (`.glb`) dengan tekstur tertanam (*embedded*); koordinat yang semula berbasis unit abstrak diskalakan secara eksplisit ke satuan **meter** agar wajar di dunia nyata; orientasi origin dan sumbu $+y$ disesuaikan agar menapak lantai; posisi koordinat `data-position` dan `data-normal` pada `hotspots.json` dihitung ulang menempel pada permukaan mesh baru; serta penambahan atribut `autoplay` dan `animation-name` pada `<model-viewer>` jika memuat animasi Modul 4. Sebaliknya, hal yang **tidak berubah** adalah shell arsitektur HTML/JavaScript: logika injeksi hotspot dinamis dari JSON, transisi opasitas oklusi CSS, interaktivitas panel info bilingual, alur kuis, serta pola peluncuran sesi WebXR AR multi-platform yang aman disajikan via HTTPS.

---

#### Pertanyaan L3.6: Refleksi Pengembang vs. `<model-viewer>`
**Apa yang diambil alih oleh `<model-viewer>` dan apa yang tetap menjadi tanggung jawab pengembang grafika?**

**Jawaban Singkat:**
`<model-viewer>` mengambil alih infrastruktur teknis tingkat rendah: inisialisasi sesi WebXR Device API, handoff platform (Scene Viewer pada Android / Quick Look pada iOS), rendering WebGL dengan pencahayaan IBL, rotasi kamera sentuh (*orbit controls*), dan reduksi opasitas oklusi hotspot. Namun, **tanggung jawab mutlak yang tetap berada di tangan pengembang** adalah: memastikan kalibrasi skala fisik metrik (satuan meter nyata), riset kurasi konten edukasi dan kebenaran sejarah, integritas lisensi dan dokumentasi provenance aset, serta penempatan presisi koordinat 3D hotspot pada topologi permukaan model.

---

## Bagian III: Tugas Analisis (Analysis Assignment A1–A5)

---

### Pertanyaan A1: Analisis Capture & Ray Pinhole Manual
**Rangkum temuan penangkapan kamera, hitungan tangan inversi pinhole ponsel, dan pencocokan komputasi kode $\ge 3$ desimal!**

**Jawaban Singkat:**
Penangkapan multi-view memanfaatkan 8 sudut cincin sintetis terkalibrasi (`capture.py`). Perhitungan tangan inversi pinhole untuk kamera ponsel 12 MP ekuivalen 24mm ($f_\text{px} = 2797.900\text{ px}$) pada piksel $(3000, 1000)$ menghasilkan arah tak-ternormalisasi $(0.3517, 0.1830, -1.0000)$ dan vektor satuan **$(0.3269, 0.1701, -0.9296)$**. Eksekusi program `lab1_my_pixel_ray.py` menghasilkan nilai identik hingga 4 angka di belakang koma, membuktikan pemahaman mendalam inversi grafika 2D $\to$ 3D.

---

### Pertanyaan A2: Analisis Renderer dari Nol & Verifikasi Gradien
**Rangkum hasil pembuktian gradien finite difference, eksperimen break-it, dan rekonstruksi bentuk adegan tambahan!**

**Jawaban Singkat:**
Renderer diferensiabel NumPy murni mereproduksi angka E1 `(0.625, 0, -0.781)` dan E2 bobot `(0.5, 0.25, 0.25)`. Verifikasi gradien *central finite difference* membuktikan gradien analitik cocok dengan galat terburuk $\max |\text{err}| = \mathbf{4.89 \times 10^{-11}}$. Skrip break-it membuktikan bahwa menghilangkan suku oklusi sufiks membuat galat melonjak ke $\mathbf{0.191}$ ($3.9 \times 10^9\times$). Penambahan bentuk asli Altar Perwara Pendamping ($x, z \in [0.58, 0.82]$) berhasil dilatih pada grid $12^3$ mencapai rata-rata PSNR latih **$20.21\text{ dB}$** dan novel view **$14.61\text{ dB}$**.

---

### Pertanyaan A3: Analisis Diagnose-and-Fix & Eksperimen Pitfall
**Rangkum bukti kelemahan evaluasi hanya pada sudut latih, perbaikan sebaran view, dan hasil numerik perbaikan pitfall!**

**Jawaban Singkat:**
Model 2-view $[0^\circ, 20^\circ]$ mencatat PSNR latih $20.95\text{ dB}$ namun mengalami *shape collapse* pada novel view $190^\circ$ ($9.35\text{ dB}$). Penyebaran sudut pandang pada model 8-view memulihkan novel view menjadi $11.99\text{ dB}$ (**peningkatan $+2.64\text{ dB} > 1.0\text{ dB}$**). Eksperimen pitfall membuktikan inisialisasi $\sigma_\text{raw} = -5.0$ melumpuhkan gradien ($\text{sigmoid}(-5) \approx 0.0067$) dan mengunci PSNR pada $12.21\text{ dB}$ vs inisialisasi netral $0.0$ di $17.56\text{ dB}$. Penambahan kamera ke-3 pada $160^\circ$ memulihkan novel view sebesar $+2.07\text{ dB}$.

---

### Pertanyaan A4: Analisis Aplikasi AR, Rekonsiliasi Oklusi, & Keterbatasan
**Rangkum verifikasi aplikasi AR, rekonsiliasi perilaku oklusi, dan sebutkan minimal 2 kondisi keterbatasan konkret!**

**Jawaban Singkat:**
Aplikasi AR Explainer meluluskan seluruh 10 uji Playwright. Uji oklusi empiris membuktikan `<model-viewer>` mereduksi opasitas hotspot terhalang ke `0.25` pada sudut belakang ($180^\circ, 215^\circ, 270^\circ$), cocok dengan prediksi tertulis commit `5276d70`.  
**4 Batasan Sistem Konkret:**
1. *Beban Poligon Seluler:* Model kompleks (>50k poligon / tekstur 4K) memicu pelambatan performa WebGL pada GPU ponsel, mewajibkan dekimasi poligon dan kompresi Basis Universal.
2. *Hotspot Ruang Interior:* Titik anotasi di dalam bilik candi tertutup tidak dapat diklik dari luar tanpa fitur pemotongan bidang geometri (*cross-section clipping plane*).
3. *Kompatibilitas iOS WebXR:* Safari iOS versi lama membutuhkan berkas Apple USDZ untuk Quick Look alih-alih rendering in-page WebXR GLB.
4. *Kewajiban Protokol HTTPS:* Akses sensor AR diblokir ketat oleh peramban seluler pada protokol HTTP biasa, mewajibkan penyajian melalui domain terenkripsi HTTPS (GitHub Pages).

---

### Pertanyaan A5: Kesiapan Reproducibility & Sidang Lisan (Viva)
**Bagaimana kesiapan replikasi mandiri, deployment HTTPS, dan penguasaan materi untuk sidang lisan?**

**Jawaban Singkat:**
- **Replikasi Bersih:** Panduan [reproduce_from_clean.md](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/reproduce_from_clean.md) dan simulasi kloning bersih memvalidasi kelulusan 20 pemeriksaan test suite dan GLB regenerasi deterministik.
- **Deployment:** Alur kerja GitHub Actions [.github/workflows/pages.yml](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/.github/workflows/pages.yml) siap mempublikasikan aplikasi pada domain aman HTTPS.
- **Sidang Lisan (Viva):** Mahasiswa siap mendemonstrasikan secara langsung eksekusi `python tests.py` (20 ok), membuka AR pada ponsel, menelusuri riwayat 6 commit repositori (termasuk commit `5276d70` prediksi oklusi sebelum uji), serta menjelaskan mengapa softplus/sigmoid digunakan dan apa yang terjadi jika ray menembus ruang hampa (terangkum lengkap pada [viva_notes.md](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/viva_notes.md)).

---

## Lampiran A: Matriks Penelusuran Tugas (Traceability Matrix)

| ID Soal PDF | Deskripsi Butir Tugas | Nomor Bab / Pertanyaan | Berkas Bukti Nyata | Status |
|---|---|---|---|:---:|
| **Q1.(a)** | Inversi pinhole & arah vs. titik | Bagian I, Q1.(a) | Rumus inversi geometris | ✔ |
| **Q1.(b)** | Hitungan manual ray E1 (0.8, 0, -1) | Bagian I, Q1.(b) | [ray_generator.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/ray_generator.py) | ✔ |
| **Q1.(c)** | Negasi komponen vertikal $y$ | Bagian I, Q1.(c) | Analisis koordinat raster | ✔ |
| **Q2.(a)** | Opasitas $\alpha$, batas $\sigma \to 0$ dan $\infty$ | Bagian I, Q2.(a) | Hukum Beer-Lambert | ✔ |
| **Q2.(b)** | Definisi transmitansi $T_i$ & bobot $w_i$ | Bagian I, Q2.(b) | Hukum oklusi radiometrik | ✔ |
| **Q2.(c)** | Hitungan manual compositing E2 | Bagian I, Q2.(c) | [volume_render.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/volume_render.py) | ✔ |
| **Q3.(a)** | Renderer diferensiabel & inverse learning | Bagian I, Q3.(a) | Aturan rantai kalkulus | ✔ |
| **Q3.(b)** | Pembatasan softplus/sigmoid & $\sigma < 0$ | Bagian I, Q3.(b) | Analisis bencana optik | ✔ |
| **Q3.(c)** | Verifikasi finite difference (kata sendiri) | Bagian I, Q3.(c) | Ekspansi deret Taylor | ✔ |
| **Q4.(a)–(d)** | Insiden ArtStation & Nefertiti, provenance | Bagian I, Q4.(a)–(d) | Rujukan sumber bertanggal | ✔ |
| **Q5** | AR marker vs. markerless & skala metrik | Bagian I, Q5 | Analisis sensorik SLAM | ✔ |
| **Lab 1.1** | Pencatatan toolchain nyata | Bagian II, L1.1 | [evidence/baseline/toolchain.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/baseline/toolchain.txt) | ✔ |
| **Lab 1.2** | Penangkapan mandiri / deklarasi fallback | Bagian II, L1.2 | [evidence/lab2/capture.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab2/capture.txt) | ✔ |
| **Lab 1.3** | Kajian dokumentasi Nerfstudio | Bagian II, L1.3 | Analisis model kamera | ✔ |
| **Lab 1.4** | Perhitungan ray kamera ponsel ($\ge 3$ desimal) | Bagian II, L1.4 | [evidence/lab1/my_pixel_ray.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab1/my_pixel_ray.txt) | ✔ |
| **Lab 1.5** | Refleksi kasus etika, lisensi, linter | Bagian II, L1.5 | [check_provenance.py](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/check_provenance.py) | ✔ |
| **Lab 2.1a** | Reproduksi angka Contoh E1–E2 | Bagian II, L2.1a | [evidence/baseline/ray_generator.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/baseline/ray_generator.txt) | ✔ |
| **Lab 2.1b** | Bentuk scene asli & pelatihan voxel | Bagian II, L2.1b | [evidence/lab2/fit_nerf_toy.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab2/fit_nerf_toy.txt) | ✔ |
| **Lab 2.2** | Finite difference & break-it check | Bagian II, L2.2 | [evidence/lab2/break_gradient_output.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab2/break_gradient_output.txt) | ✔ |
| **Lab 2.3** | Diagnose-and-fix ($> 1.0\text{ dB}$) | Bagian II, L2.3 | [evidence/lab2/nerf_bug_output.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab2/nerf_bug_output.txt) | ✔ |
| **Lab 2.4** | Perbaikan berbasis pitfall ($\sigma_\text{raw}$ sweep) | Bagian II, L2.4 | [evidence/lab2/sigma_init_sweep.csv](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab2/sigma_init_sweep.csv) | ✔ |
| **Lab 3.1** | Model 3D metrik & hotspot budaya | Bagian II, L3.1 | [ar_app/assets/pusaka_temple.glb](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/ar_app/assets/pusaka_temple.glb) | ✔ |
| **Lab 3.2** | Prediksi oklusi tertulis $\to$ uji $\to$ rekonsiliasi | Bagian II, L3.2 | Commit `5276d70` & [occlusion_test.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab3/occlusion_test.txt) | ✔ |
| **Lab 3.3** | Publikasi aman HTTPS (GitHub Pages) | Bagian II, L3.3 | [.github/workflows/pages.yml](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/.github/workflows/pages.yml) | ✔ |
| **Lab 3.4** | Replikasi clean-clone & verifikasi perangkat | Bagian II, L3.4 | [evidence/lab3/clean_clone_transcript.txt](file:///c:/Users/renal/Downloads/GrafikaKomputer/Module5/evidence/lab3/clean_clone_transcript.txt) | ✔ |
| **Lab 3.5** | Paragraf integrasi capstone (Modul 3/4) | Bagian II, L3.5 | Analisis teknis format glTF | ✔ |
| **Lab 3.6** | Refleksi arsitektur `<model-viewer>` | Bagian II, L3.6 | Ulasan tanggung jawab rekayasa | ✔ |
| **A1–A5** | Struktur wajib Analysis Assignment | Bagian III, A1–A5 | Seluruh berkas bukti pendukung | ✔ |

---

## Lampiran B: Registri Lengkap Placeholder Gambar Laporan

| ID Placeholder | File Target PNG | Lokasi Direktori Bukti | Caption Gambar Laporan | Pengambilan |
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
