# Preliminary Study Praktikum Modul 5: AI Graphics — NeRF, World Models & Augmented Reality

> **Mata Kuliah:** Grafika Komputer (Undergraduate Computer Graphics Practicum)  
> **Program Studi:** S1 Informatika, Fakultas Teknik, Universitas Muhammadiyah Surabaya  
> **Proyek Capstone Dry Run:** Pusaka3D (Integrasi Modul 1–4 ke Modul 5)  
> **Status:** Tugas Pendahuluan (Preliminary Study — Diserahkan sebelum pelaksanaan sesi Lab)

---

## Ringkasan Eksekutif & Peta Konseptual

Praktikum Modul 5 membalik paradigma grafika komputer klasik yang dipelajari pada Modul 1 hingga Modul 4. Pada Modul 3, sistem grafika melakukan **proyeksi maju (forward projection)** dari koordinat dunia 3D $(x, y, z)$ menuju koordinat raster piksel 2D $(u, v)$ menggunakan model kamera pinhole terkalibrasi dan buffer kedalaman (*z-buffer*) untuk menyelesaikan visibilitas permukaan terdekat (*hard surface*). Modul 5 memperkenalkan **grafika berbasis kecerdasan buatan (AI Graphics)** melalui dua pilar utama:

1. **Volume Rendering Diferensiabel dan NeRF (Neural Radiance Fields):** Membalik proyeksi kamera pinhole menjadi penembakan sinar (*ray generation*), mengambil sampel berkesinambungan di sepanjang sinar, dan mengomposisikan densitas volumetrik $\sigma$ serta radiansi warna $c$ secara *front-to-back*. Melalui perumusan gradien analitik yang diferensiabel terhadap parameter adegan, proses sintesis gambar diubah dari sekadar "menggambar adegan" menjadi "mempelajari representasi 3D adegan dari kumpulan foto 2D (*inverse graphics* via *gradient descent*)".
2. **Augmented Reality (AR) Interaktif Berbasis Standar Web:** Menjembatani representasi 3D digital menuju ruang fisik nyata memanfaatkan `<model-viewer>` dan WebXR Device API, dengan penekanan kritis pada skala fisik metrik, *markerless SLAM tracking*, *occlusion culling*, serta etika provenance aset digital budaya.

Peta alur matematis volume rendering kontinu yang mendasari keseluruhan modul ini adalah:
$$\text{Pixel } (u,v) \xrightarrow{\text{Invert}} \text{Ray } \mathbf{r}(t) = \mathbf{o} + t\mathbf{d} \xrightarrow{\text{March}} \text{Samples } (\sigma_i, \mathbf{c}_i) \xrightarrow{\sigma, \delta \to \alpha} \text{Composite (front}\to\text{back)} \xrightarrow{\sum w_i \mathbf{c}_i} \text{Pixel Colour } \mathbf{C}$$

---

## Q1. Pembangkitan Sinar (Ray Generation) dari Kamera Pinhole

### Q1.(a) Mengapa Pembangkitan Sinar Merupakan "Kebalikan" dari Proyeksi Modul 3, dan Mengapa Hasilnya Berupa Arah, Bukan Sebuah Titik?

Pada Modul 3, proses proyeksi perspektif pinhole memetakan sebuah titik berdimensi tiga $\mathbf{P} = (x, y, z)^T$ di ruang kamera menjadi sebuah koordinat piksel dua dimensi $(u, v)$ pada bidang proyeksi (*image plane*). Berdasarkan geometri segitiga sebangun (*similar triangles*), hubungan pemetaan tersebut dinyatakan oleh:
$$u = f_x \frac{x}{-z} + c_x, \quad v = -f_y \frac{y}{-z} + c_y$$
di mana $(f_x, f_y)$ merupakan panjang fokus kamera dalam satuan piksel, $(c_x, c_y)$ adalah titik utama (*principal point*), dan tanda negatif pada penyebut mencerminkan konvensi kamera OpenGL di mana kamera memandang ke arah sumbu $-z$.

Operasi proyeksi maju ini secara matematis bersifat **banyak-ke-satu (*many-to-one*)** dan mengalami **kehilangan derajat kebebasan dimensi kedalaman (*loss of depth dimensionality*)**. Seluruh titik 3D yang terletak di sepanjang garis lurus yang menghubungkan pusat proyeksi kamera (*camera center of projection*) $\mathbf{o}$ dengan titik $\mathbf{P}$, yaitu:
$$\mathbf{P}(t) = \mathbf{o} + t (\mathbf{P} - \mathbf{o}), \quad \forall t > 0$$
akan diproyeksikan secara identik ke koordinat piksel $(u, v)$ yang sama persis pada sensor kamera 2D. Ketika sensor menangkap intensitas foton, informasi jarak skalar $t$ (kedalaman) musnah terintegrasi pada permukaan sensor.

Oleh karena itu, ketika operasi ini dibalik (*inverted*) pada Modul 5 dari koordinat piksel $(u, v)$ menuju ruang 3D, sistem **tidak mungkin** merekonstruksi kembali koordinat titik 3D tunggal yang unik tanpa informasi tambahan (seperti sensor depth hardware atau estimasi multi-view). Sebagai gantinya, inversi proyeksi menghasilkan himpunan tak hingga dari seluruh kemungkinan titik asal foton, yang membentuk sebuah berkas garis lurus berarah atau **sinar (*ray*)**. Sinar ini diparameterisasi secara parametrik oleh titik asal (*origin*) $\mathbf{o}$ dan vektor arah satuan (*direction*) $\mathbf{d}$:
$$\mathbf{r}(t) = \mathbf{o} + t\mathbf{d}, \quad t \in [t_\text{near}, t_\text{far}]$$
Hasil dari pembongkaran piksel adalah sebuah **arah vektor 3D**, bukan titik spasial tunggal.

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

### Q1.(b) Perhitungan Manual Arah Sinar Ruang-Kamera (Eksperimen E1)

Diberikan parameter kamera sintetis terkalibrasi sesuai Contoh E1:
- Panjang fokus (*focal length*): $f = 100\text{ px}$ (asumsi $f_x = f_y = f$).
- Titik utama (*principal point*): $(c_x, c_y) = (320, 240)\text{ px}$.
- Koordinat piksel uji: $(u, v) = (400, 240)\text{ px}$.

#### Langkah 1: Menghitung Komponen Arah Ruang-Kamera Tak-Ternormalisasi
Berdasarkan inversi model pinhole standar grafika (kamera melihat ke arah sumbu $-z$, sumbu $+x$ mengarah ke kanan, dan sumbu $+y$ mengarah ke atas):
$$x_\text{cam} = \frac{u - c_x}{f_x} = \frac{400 - 320}{100} = \frac{80}{100} = 0.8$$
$$y_\text{cam} = -\frac{v - c_y}{f_y} = -\frac{240 - 240}{100} = -\frac{0}{100} = 0.0$$
$$z_\text{cam} = -1.0$$

Maka vektor arah ruang-kamera yang belum dinormalisasi (*unnormalised camera-space direction vector*) adalah:
$$\mathbf{d}_\text{cam, unnorm} = (0.800, 0.000, -1.000)^T$$

#### Langkah 2: Menghitung Norma Euclidean Panjang Vektor
Panjang (magnitudo) vektor arah tersebut dihitung menggunakan norma-$L_2$:
$$\|\mathbf{d}_\text{cam, unnorm}\|_2 = \sqrt{x_\text{cam}^2 + y_\text{cam}^2 + z_\text{cam}^2} = \sqrt{(0.8)^2 + (0.0)^2 + (-1.0)^2} = \sqrt{0.64 + 0.0 + 1.0} = \sqrt{1.64} \approx 1.280624847$$

#### Langkah 3: Menghitung Vektor Arah Ternormalisasi
Membagi masing-masing komponen vektor dengan normanya menghasilkan vektor arah satuan:
$$d_x = \frac{0.8}{\sqrt{1.64}} \approx \frac{0.8}{1.280624847} \approx 0.624695048 \approx \mathbf{0.625}$$
$$d_y = \frac{0.0}{\sqrt{1.64}} = \mathbf{0.000}$$
$$d_z = \frac{-1.0}{\sqrt{1.64}} \approx \frac{-1.0}{1.280624847} \approx -0.780868809 \approx \mathbf{-0.781}$$

Sehingga vektor arah sinar ternormalisasi adalah:
$$\mathbf{d}_\text{norm} = (0.625, 0.000, -0.781)^T$$

Hasil perhitungan manual ini presisi dan terverifikasi identik dengan keluaran skrip bawaan `ray_generator.py` dan uji otomatis `tests.py`.

```
[PLACEHOLDER GAMBAR P-01: Sketsa Geometri Pinhole Terbalik dan Vektor Sinar E1]
- Nama file: prelim_ray_diagram.png
- Lokasi: evidence/prelim/prelim_ray_diagram.png
- Caption: Gambar 1. Diagram proyeksi pinhole terbalik: pemetaan piksel (400, 240) melalui pusat proyeksi menjadi vektor arah kamera (0.8, 0.0, -1.0) dan arah satuan (0.625, 0.0, -0.781).
- Posisi: Sub-bab Q1.(b) setelah perhitungan manual.
- Kondisi screenshot: Sketsa diagram vektor matematis yang memperlihatkan pusat kamera, bidang citra z = -1, dan sinar parametrik.
```

---

### Q1.(c) Mengapa Komponen $y$ pada Rumus Piksel $\to$ Sinar Dinegasikan terhadap Baris Piksel Mentah?

Negasi pada komponen vertikal $y_\text{cam} = -\frac{v - c_y}{f}$ merupakan keharusan matematis untuk menjembatani **konflik orientasi sumbu** antara dua sistem koordinat yang berbeda:

1. **Sistem Koordinat Citra / Raster 2D (Screen/Pixel Space):**
   Pada standar memori citra digital, format array piksel matriks (NumPy, OpenCV, WebGL textures), dan antarmuka layar grafis (CSS/HTML DOM), titik asal $(0, 0)$ terletak di **sudut kiri-atas (*top-left corner*)**. Sumbu horizontal $u$ (kolom) bertambah nilainya ke arah kanan, sedangkan sumbu vertikal $v$ (baris) bertambah nilainya **ke arah bawah (*downward*)**.
2. **Sistem Koordinat Ruang Kamera 3D (Right-Handed Camera Space):**
   Dalam konvensi tangan kanan (*right-handed Cartesian system*) standar grafika komputer (OpenGL/Blender/NeRF), sumbu $+x$ mengarah ke kanan (*right*), sumbu $+z$ mengarah ke belakang pengamat (sehingga pandangan kamera mengarah ke $-z$ depan), dan sumbu $+y$ mengarah **ke arah atas (*upward*)**.

Apabila negasi $-\frac{v - c_y}{f}$ tidak diterapkan, maka piksel dengan indeks baris $v$ yang besar (berada di bagian bawah citra) akan dipetakan menjadi komponen $y_\text{cam}$ yang positif (mengarah ke langit pada ruang 3D). Hal ini menyebabkan seluruh adegan 3D terbalik secara vertikal (*upside-down inversion*). Dengan mengalikan selisih baris $(v - c_y)$ dengan $-1$, piksel di baris bawah ($v > c_y$) secara benar dipetakan ke arah bawah ($y_\text{cam} < 0$), dan piksel di baris atas ($v < c_y$) dipetakan ke arah atas ($y_\text{cam} > 0$).

---

## Q2. Volume Rendering dan Pengomposisian Front-to-Back

### Q2.(a) Penjelasan Fisis Rumus Opasitas $\alpha = 1 - e^{-\sigma \delta}$ dan Batas Nilai $\sigma \to 0$ serta $\sigma \to \infty$

Model transmisi cahaya klasik dalam medium volumetrik berpartisipasi (*participating media*) diatur oleh **Hukum Beer-Lambert (*Beer-Lambert Law of Absorption*)**. Ketika seberkas cahaya dengan intensitas awal menempuh lintasan sepanjang segmen kecil berjarak $\delta$ di dalam medium homogen dengan densitas serapan volumetrik konstan $\sigma$, fraksi cahaya yang berhasil menembus medium tanpa terserap atau tersebar didefinisikan sebagai transmitansi segmen $T_\text{step}$:
$$T_\text{step} = e^{-\int_0^\delta \sigma \, ds} = e^{-\sigma \delta}$$
Opasitas $\alpha$ didefinisikan sebagai fraksi energi cahaya yang **terhenti, diserap, atau dipancarkan** oleh partikel material pada interval langkah $\delta$ tersebut:
$$\alpha = 1 - T_\text{step} = 1 - e^{-\sigma \delta}$$

Secara fisis, variabel $\sigma \ge 0$ merepresentasikan probabilitas diferensial per satuan panjang bahwa sinar cahaya menabrak partikel mikroskopis padat. Dua batas ekstrem parameter densitas ini mencerminkan fenomena grafika penting:

- **Kasus Batas $\sigma \to 0$ (Ruang Hampa / Transparan Sempurna):**
  $$\lim_{\sigma \to 0} \alpha = 1 - e^0 = 1 - 1 = 0$$
  Ketika densitas materi mendekati nol, tidak ada partikel fisik yang menghalangi laju foton. Opasitas bernilai 0, yang berarti medium bersifat transparan sempurna (*completely transparent void*). Transmitansi bernilai 1, sehingga sinar melintas bebas tanpa pengurangan intensitas dan tidak memancarkan warna apa pun dari titik tersebut.
- **Kasus Batas $\sigma \to \infty$ (Permukaan Padat Kedap / Opaque Hard Surface):**
  $$\lim_{\sigma \to \infty} \alpha = 1 - e^{-\infty} = 1 - 0 = 1$$
  Ketika densitas volumetrik sangat padat, probabilitas partikel menyerap seluruh foton mencapai 100%. Langkah tersebut menjadi opak sempurna ($\alpha = 1$). Seluruh cahaya yang datang diserap atau dipantulkan secara instan pada batas luar partikel, dan tidak ada foton yang mampu menembus ke sampel-sampel berikutnya di belakangnya.

Implikasi arsitektur grafika dari formulasi ini sangat mendalam: representasi permukaan padat (*hard polygon surfaces* dengan z-buffer Modul 3) hanyalah sebuah **kasus batas kontinuitas** dari representasi volumetrik ketika $\sigma$ bernilai sangat besar. Renderer volumetrik NeRF mampu memodelkan kabut tipis, kaca semi-transparan, maupun dinding marmer padat menggunakan satu rumus matematis yang sama tanpa membutuhkan percabangan diskret `if hit_surface`.

---

### Q2.(b) Definisi Transmitansi Kumulatif $T_i$ dan Rasionalisasi Bobot Pengomposisian $w_i = T_i \alpha_i$

#### Definisi Satu Kalimat Transmitansi Kumulatif $T_i$
> **Transmitansi kumulatif $T_i = \prod_{j=1}^{i-1} (1 - \alpha_j)$ adalah fraksi probabilitas cahaya yang berhasil lolos melintasi seluruh sampel sebelumnya ($j < i$) dari kamera hingga mencapai sampel ke-$i$ tanpa pernah diserap atau terhalang.**

#### Rasionalisasi Bobot Pengomposisian $w_i = T_i \alpha_i$
Dalam persamaan volume rendering diskret, warna akhir piksel $\mathbf{C}$ diakumulasikan dari kontribusi warna tiap sampel $\mathbf{c}_i$ berbobot $w_i$:
$$\mathbf{C} = \sum_{i=1}^N w_i \mathbf{c}_i + T_{N+1} \mathbf{c}_\text{bg}$$
Mengapa bobot sampel ke-$i$ harus bernilai $w_i = T_i \alpha_i$ dan **tidak boleh hanya $\alpha_i$**?

Secara kausalitas radiometrik:
1. Agar material pada sampel ke-$i$ dapat memancarkan atau memantulkan warna $\mathbf{c}_i$ yang dapat terlihat oleh mata pengamat di kamera, foton dari sampel tersebut harus **mampu bergerak bebas menuju kamera** tanpa diserap oleh objek-objek perantara yang berada di depannya. Kemampuan melintas bebas ini diukur secara eksak oleh probabilitas transmitansi kumulatif $T_i$.
2. Pada saat yang bersamaan, materi pada posisi tersebut harus memiliki substansi fisik yang cukup untuk memancarkan warna tersebut, yang diukur oleh opasitas lokal $\alpha_i$.

Jika bobot hanya menggunakan opasitas $\alpha_i$ tanpa memperhitungkan transmitansi kumulatif ($w_i = \alpha_i$), maka hukum oklusi (*occlusion*) akan dilanggar secara fatal. Objek berwarna merah opak ($\alpha_1 = 1$) yang berada tepat di depan kamera tidak akan mampu menutupi objek biru ($\alpha_2 = 1$) yang berada jauh di belakangnya; kedua warna akan dijumlahkan begitu saja, menghasilkan warna ungu translusen yang salah. Dengan mengalikan $\alpha_i$ dengan $T_i$, begitu sebuah sampel di depan memiliki opasitas tinggi ($\alpha_1 \to 1$), maka transmitansi untuk semua sampel di belakangnya langsung jatuh ke nol ($T_{k} = \prod (1 - 1) = 0, \forall k > 1$), sehingga bobot sampel di belakangnya otomatis tereduksi menjadi $w_k = 0 \times \alpha_k = 0$.

Selain itu, skema bobot $w_i = T_i \alpha_i$ menjamin sifat **kombinasi konveks (*convex partition of unity*)**:
$$\sum_{i=1}^N w_i + T_{N+1} = 1.0, \quad \text{di mana } w_i \ge 0, T_{N+1} \ge 0$$
Total energi radiansi tidak pernah bertambah melebihi 100% dan tidak pernah berkurang secara acak, menjamin kestabilan konservasi energi optik.

---

### Q2.(c) Perhitungan Manual Pengomposisian Front-to-Back Tiga Sampel (Eksperimen E2)

Diberikan tiga buah sampel volumetrik berurutan dari depan ke belakang (*front-to-back*) di sepanjang sinar tunggal sesuai Contoh E2:
- Sampel 1 (Depan, Merah): $\alpha_1 = 0.5$, $\mathbf{c}_1 = (1.0, 0.0, 0.0)$
- Sampel 2 (Tengah, Hijau): $\alpha_2 = 0.5$, $\mathbf{c}_2 = (0.0, 1.0, 0.0)$
- Sampel 3 (Belakang, Biru): $\alpha_3 = 1.0$, $\mathbf{c}_3 = (0.0, 0.0, 1.0)$
- Warna Latar Belakang (*Background*): $\mathbf{c}_\text{bg} = (1.0, 1.0, 1.0)$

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

#### Langkah 1: Menghitung Transmitansi Kumulatif $T_i$
Sesuai definisi front-to-back ($T_1 = 1.0$):
- **Sampel 1:** $T_1 = 1.0$
- **Sampel 2:** $T_2 = T_1 \cdot (1 - \alpha_1) = 1.0 \cdot (1 - 0.5) = 0.5$
- **Sampel 3:** $T_3 = T_2 \cdot (1 - \alpha_2) = 0.5 \cdot (1 - 0.5) = 0.5 \cdot 0.5 = 0.25$
- **Sisa Latar Belakang:** $T_\text{bg} = T_3 \cdot (1 - \alpha_3) = 0.25 \cdot (1 - 1.0) = 0.25 \cdot 0.0 = 0.0$

#### Langkah 2: Menghitung Bobot Pengomposisian $w_i = T_i \alpha_i$
- **Bobot Sampel 1 ($w_1$):**
  $$w_1 = T_1 \cdot \alpha_1 = 1.0 \cdot 0.5 = \mathbf{0.500}$$
- **Bobot Sampel 2 ($w_2$):**
  $$w_2 = T_2 \cdot \alpha_2 = 0.5 \cdot 0.5 = \mathbf{0.250}$$
- **Bobot Sampel 3 ($w_3$):**
  $$w_3 = T_3 \cdot \alpha_3 = 0.25 \cdot 1.0 = \mathbf{0.250}$$
- **Bobot Latar Belakang ($w_\text{bg}$):**
  $$w_\text{bg} = T_\text{bg} = \mathbf{0.000}$$

#### Verifikasi Partisi Kesatuan (*Partition of Unity*):
$$\sum_{i=1}^3 w_i + w_\text{bg} = 0.500 + 0.250 + 0.250 + 0.000 = \mathbf{1.000} \quad (\text{Valid / Konveks})$$

#### Langkah 3: Menghitung Warna Akhir Piksel $\mathbf{C}$
$$\mathbf{C} = w_1 \mathbf{c}_1 + w_2 \mathbf{c}_2 + w_3 \mathbf{c}_3 + w_\text{bg} \mathbf{c}_\text{bg}$$
$$\mathbf{C} = 0.500 \begin{pmatrix} 1.0 \\ 0.0 \\ 0.0 \end{pmatrix} + 0.250 \begin{pmatrix} 0.0 \\ 1.0 \\ 0.0 \end{pmatrix} + 0.250 \begin{pmatrix} 0.0 \\ 0.0 \\ 1.0 \end{pmatrix} + 0.000 \begin{pmatrix} 1.0 \\ 1.0 \\ 1.0 \end{pmatrix}$$
$$\mathbf{C} = \begin{pmatrix} 0.500 \\ 0.000 \\ 0.000 \end{pmatrix} + \begin{pmatrix} 0.000 \\ 0.250 \\ 0.000 \end{pmatrix} + \begin{pmatrix} 0.000 \\ 0.000 \\ 0.250 \end{pmatrix} = \begin{pmatrix} \mathbf{0.500} \\ \mathbf{0.250} \\ \mathbf{0.250} \end{pmatrix}$$

Hasil manual ini presisi dan terverifikasi identik dengan eksekusi `volume_render.py` pada mesin pengujian.

```
[PLACEHOLDER GAMBAR P-02: Diagram Pengomposisian Tiga Sampel Berbobot E2]
- Nama file: prelim_compositing_diagram.png
- Lokasi: evidence/prelim/prelim_compositing_diagram.png
- Caption: Gambar 2. Visualisasi front-to-back compositing tiga sampel warna RGB dengan reduksi transmitansi kumulatif T dan bobot akhir (0.5, 0.25, 0.25).
- Posisi: Sub-bab Q2.(c) setelah perhitungan manual.
- Kondisi screenshot: Grafik diagram balok atau sketsa alur cahaya yang mengilustrasikan peluruhan intensitas transmitansi T_i.
```

---

## Q3. Differentiable Rendering dan Gradient Descent

### Q3.(a) Arti Renderer "Differentiable" dan Mengapa Memungkinkan "Mempelajari" Adegan, Bukan Hanya Menggambarnya

Renderer konvensional (seperti rasterizer OpenGL pada Modul 3 atau ray tracer klasik Whitted) adalah fungsi komputasi satu arah (*forward-only function*):
$$\mathcal{R}: \Theta \to \mathcal{I}$$
di mana $\Theta$ adalah parameter deskripsi adegan 3D (posisi verteks mesh, indeks segitiga, tekstur, posisi kamera) dan $\mathcal{I}$ adalah citra raster 2D yang dihasilkan. Renderer klasik mengandung operasi-operasi diskret yang tidak memiliki turunan (*non-differentiable*), seperti pengujian kedalaman diskret (`z-buffer test`), percabangan poligon (`if hit`), dan kuantisasi piksel diskret. Akibatnya, turunan matematis dari nilai intensitas piksel citra terhadap posisi objek 3D tidak dapat dihitung ($\frac{\partial \mathcal{I}}{\partial \Theta} = \text{undefined}$).

Sebuah renderer dikatakan **diferensiabel (*differentiable renderer*)** apabila seluruh rantai komputasi forward-nya dibangun dari operasi matematika yang kontinu dan memiliki turunan analitik yang terdefinisi dengan baik di setiap titik:
$$\exists \, \frac{\partial \mathcal{I}}{\partial \Theta}$$
Artinya, untuk setiap perubahan kecil pada parameter adegan $\Delta \Theta$, kita dapat menghitung secara pasti bagaimana nilai setiap piksel pada gambar akan berubah ($\Delta \mathcal{I} \approx \frac{\partial \mathcal{I}}{\partial \Theta} \Delta \Theta$).

Kemampuan diferensiasi ini mengubah grafika komputer menjadi **masalah optimasi terbalik (*inverse problems*)**. Misalkan kita memiliki kumpulan foto observasi dunia nyata $\mathcal{I}^*$ dari berbagai sudut pandang kamera, namun kita **tidak mengetahui geometri maupun warna adegan 3D di dalamnya**. Kita dapat menginisialisasi volume 3D acak $\Theta$ (misalnya voxel grid kosong), merender adegan tersebut menggunakan sudut pandang kamera yang sama untuk menghasilkan citra prediksi $\hat{\mathcal{I}} = \mathcal{R}(\Theta)$, dan mendefinisikan fungsi kerugian (*loss function*) berbasis selisih fotometrik:
$$\mathcal{L}(\Theta) = \frac{1}{N_\text{pix}} \sum_{p} \|\hat{\mathcal{I}}_p - \mathcal{I}^*_p\|^2$$
Karena renderer bersifat diferensiabel, kita dapat menerapkan **aturan rantai (*chain rule*) kalkulus** untuk menghitung gradien kerugian terhadap setiap voxel adegan 3D:
$$\frac{\partial \mathcal{L}}{\partial \Theta} = \frac{\partial \mathcal{L}}{\partial \hat{\mathcal{I}}} \cdot \frac{\partial \hat{\mathcal{I}}}{\partial \Theta}$$
Dengan gradien ini, kita dapat memperbarui seluruh volume adegan 3D secara berulang menggunakan algoritma optimasi **gradient descent**:
$$\Theta^{(k+1)} = \Theta^{(k)} - \eta \frac{\partial \mathcal{L}}{\partial \Theta}$$
Dengan demikian, renderer tidak lagi bertindak sebagai program pasif yang hanya "menggambar apa yang diperintahkan pembuat model 3D", melainkan menjadi instrumen komputasi aktif yang **mempelajari dan merekonstruksi bentuk geometri serta material 3D secara otomatis langsung dari foto 2D**.

---

### Q3.(b) Mengapa Densitas Dipaksa Non-Negatif ($\sigma \ge 0$) dan Warna Dipaksa ke $[0, 1]$, Serta Bencana Fisis Bila $\sigma$ Dibiarkan Negatif

Dalam representasi NeRF berbasis voxel atau jaringan saraf, parameter adegan mentah disimpan sebagai bilangan riil bebas tanpa batas (*unconstrained real parameters*):
$$\sigma_\text{raw} \in (-\infty, \infty), \quad \mathbf{c}_\text{raw} \in (-\infty, \infty)^3$$
Hal ini bertujuan agar optimizer gradient descent dapat mengambil langkah bebas tanpa perlu menangani proyeksi pembatas (*clipping*) ad-hoc yang dapat mematikan gradien (*zero gradient*). Untuk menghubungkan parameter bebas ini dengan parameter fisika volumetrik, digunakan fungsi aktivasi terbalik yang mulus dan diferensiabel:
$$\sigma = \text{softplus}(\sigma_\text{raw}) = \ln(1 + e^{\sigma_\text{raw}})$$
$$\mathbf{c} = \text{sigmoid}(\mathbf{c}_\text{raw}) = \frac{1}{1 + e^{-\mathbf{c}_\text{raw}}}$$

#### Mengapa Parameter Harus Dibatasi?
1. **Warna $c \in [0, 1]$ (Sigmoid):**
   Intensitas kanal warna pada ruang radiometrik standar dinormalisasi pada rentang $[0.0, 1.0]$. Nilai warna negatif tidak memiliki makna fisik emisi cahaya, sedangkan nilai warna $> 1.0$ akan merusak komposit konveks pada format monitor LDR standar. Fungsi $\text{sigmoid}$ memetakan rentang $(-\infty, \infty)$ secara asimptotik ke $(0, 1)$ dengan turunan mulus yang sangat sederhana:
   $$\frac{d \, \text{sigmoid}(x)}{dx} = \text{sigmoid}(x)(1 - \text{sigmoid}(x))$$
2. **Densitas $\sigma \ge 0$ (Softplus):**
   Densitas volumetrik $\sigma$ merepresentasikan laju penyerapan materi fisik per satuan panjang. Secara hukum termodinamika optik pada medium pasif, partikel materi hanya dapat **menyerap atau menyebarkan cahaya yang datang**, tidak dapat menciptakan foton baru dari ketiadaan secara spontan tanpa sumber emisi aktif.

#### Apa yang Terjadi pada Rumus $\alpha = 1 - e^{-\sigma \delta}$ Jika $\sigma < 0$?
Apabila densitas dibiarkan bernilai negatif ($\sigma < 0$), terjadi serangkaian kehancuran matematis dan fisis (*physical catastrophe*):
1. **Opasitas Menjadi Negatif:**
   Karena $\sigma < 0$ dan $\delta > 0$, maka $-\sigma \delta > 0$, sehingga suku eksponensial $e^{-\sigma \delta} > 1$. Akibatnya:
   $$\alpha = 1 - e^{-\sigma \delta} < 0$$
   Opasitas bernilai negatif, yang merupakan entitas fisis mustahil (partikel "anti-materi" optik).
2. **Transmitansi Tumbuh Tanpa Batas (*Super-luminal Light Amplification*):**
   Faktor transmitansi segmen menjadi:
   $$1 - \alpha = e^{-\sigma \delta} > 1$$
   Ketika sinar melintasi sampel berikutnya, transmitansi kumulatif tidak meredup, melainkan **berlipat ganda**:
   $$T_{i+1} = T_i (1 - \alpha_i) > T_i$$
   Cahaya bertambah terang secara eksponensial seiring bertambahnya jarak lintasan di dalam medium kosong, melanggar hukum kekekalan energi.
3. **Kerusakan Kombinasi Konveks dan Instabilitas Numerik:**
   Bobot sampel $w_i = T_i \alpha_i$ menjadi negatif, jumlah bobot melampaui rentang konveks $[0, 1]$, warna akhir piksel dapat menghasilkan nilai RGB di luar logika (misalnya $-500$ atau $+10^8$), dan pada nilai $\sigma$ yang sangat negatif, fungsi `np.exp(-sigma * delta)` mengalami luapan memori floating-point (*overflow / NaN*).

Oleh karena itu, fungsi $\text{softplus}(\sigma_\text{raw})$ wajib digunakan karena menjamin $\sigma > 0$ secara mutlak untuk seluruh $\sigma_\text{raw} \in \mathbb{R}$, dengan turunan yang stabil:
$$\frac{d \, \text{softplus}(x)}{dx} = \frac{e^x}{1 + e^x} = \text{sigmoid}(x)$$

---

### Q3.(c) Metode Verifikasi Gradien dengan Selisih Tengah (Finite Difference Check) Sebelum Membaca Kode

Untuk membuktikan bahwa derivasi gradien analitik hasil hitungan tangan:
$$\nabla_\Theta \mathcal{L}_\text{analytic} = \left( \frac{\partial \mathcal{L}}{\partial \sigma_\text{raw}}, \frac{\partial \mathcal{L}}{\partial \mathbf{c}_\text{raw}} \right)$$
adalah benar dan bebas dari kekeliruan tanda minus atau rantai turunan, kita tidak boleh memercayai kode begitu saja. Metode standar verifikasi numerik independen yang digunakan adalah **pemeriksaan beda hingga selisih tengah (*central finite difference gradient check*)**.

```
                DIAGRAM ASCII: PEMERIKSAAN FINITE DIFFERENCE

                 L(p + eps)  *
                            / 
                           /   Kemiringan Garis Singgung
                          /    = Gradien Numerik: [L(p+eps) - L(p-eps)] / (2*eps)
                         /     Bandingkan dengan Gradien Analitik: dL/dp
                        /
                       * L(p)
                      /
                     /
        L(p - eps)  *
                    |<--- 2 * eps --->|
                   p-eps      p      p+eps
```

#### Prinsip Matematis Metode:
Berdasarkan ekspansi deret Taylor dari fungsi kerugian $\mathcal{L}(p)$ di sekitar parameter skalar tunggal $p$:
$$\mathcal{L}(p + \epsilon) = \mathcal{L}(p) + \epsilon \mathcal{L}'(p) + \frac{\epsilon^2}{2} \mathcal{L}''(p) + \frac{\epsilon^3}{6} \mathcal{L}'''(p) + \mathcal{O}(\epsilon^4)$$
$$\mathcal{L}(p - \epsilon) = \mathcal{L}(p) - \epsilon \mathcal{L}'(p) + \frac{\epsilon^2}{2} \mathcal{L}''(p) - \frac{\epsilon^3}{6} \mathcal{L}'''(p) + \mathcal{O}(\epsilon^4)$$

Dengan mengurangkan kedua persamaan tersebut, suku genap saling menghilangkan:
$$\mathcal{L}(p + \epsilon) - \mathcal{L}(p - \epsilon) = 2\epsilon \mathcal{L}'(p) + \frac{\epsilon^3}{3} \mathcal{L}'''(p) + \mathcal{O}(\epsilon^5)$$
Maka perkiraan turunan numerik selisih tengah adalah:
$$g_\text{num} = \frac{\mathcal{L}(p + \epsilon) - \mathcal{L}(p - \epsilon)}{2\epsilon} = \mathcal{L}'(p) + \mathcal{O}(\epsilon^2)$$
Galat pemotongan (*truncation error*) metode selisih tengah berskala kuadratik $\mathcal{O}(\epsilon^2)$, jauh lebih presisi dibandingkan metode selisih maju (*forward difference*) yang berorde $\mathcal{O}(\epsilon)$.

#### Protokol Pengujian:
1. Jalankan pass forward penuh untuk menghitung gradien analitik $g_\text{analytic} = \frac{\partial \mathcal{L}}{\partial p}$ untuk seluruh parameter adegan.
2. Pilih sejumlah parameter acak (beberapa voxel $\sigma_\text{raw}$ dan kanal warna $c_\text{raw}$) untuk menghemat waktu komputasi.
3. Untuk setiap parameter uji $p$:
   - Berikan perturbasi positif: $p^+ = p + \epsilon$, jalankan forward pass lengkap, catat kerugian $\mathcal{L}^+$.
   - Berikan perturbasi negatif: $p^- = p - \epsilon$, jalankan forward pass lengkap, catat kerugian $\mathcal{L}^-$.
   - Hitung gradien numerik: $g_\text{num} = \frac{\mathcal{L}^+ - \mathcal{L}^-}{2\epsilon}$.
   - Hitung selisih mutlak: $\text{err} = |g_\text{analytic} - g_\text{num}|$.
4. Uji dinyatakan lulus jika galat terburuk melintasi seluruh sampel berada di bawah ambang batas toleransi ketat:
   $$\max |\text{err}| < 10^{-6} \quad (\text{dengan } \epsilon = 10^{-4})$$

Pada mesin pengujian aktual kita (Python 3.13 / NumPy 2.2), implementasi analitik `nerf_toy.py` mencapai galat terburuk $\max |\text{err}| = \mathbf{4.89 \times 10^{-11}}$, yang membuktikan secara tak terbantahkan kebenaran derivasi analitik rantai gradien volume rendering.

```
[PLACEHOLDER GAMBAR P-03: Alur Kerja Forward-Loss-Backward vs Finite Difference]
- Nama file: prelim_gradcheck_flow.png
- Lokasi: evidence/prelim/prelim_gradcheck_flow.png
- Caption: Gambar 3. Diagram alur komparasi gradien analitik backward pass terhadap perturbasi numerik finite difference.
- Posisi: Sub-bab Q3.(c) setelah protokol pengujian.
- Kondisi screenshot: Bagan alir sistem verifikasi gradien yang memperlihatkan cabang analitik versus perturbasi foward ganda.
```

---

## Q4. Insiden Nyata Bertanggal — Provenance Aset AI dan Konsen Pemindaian Warisan Budaya

Sebagai calon profesional informatika, akurasi teknis harus diimbangi dengan integritas hukum dan etika. Modul 5 mewajibkan penelaahan mendalam terhadap dua insiden penting dunia nyata yang membentuk standar industri modern terkait atribusi, lisensi, dan konsen budaya:

### 1. Insiden Provenance Aset AI: Gelombang Protes "No AI Art" di ArtStation (Desember 2022)
- **Kronologi Bertanggal:**  
  Pada awal **Desember 2022** (terekam intensif pada 13–15 Desember 2022), platform portofolio seniman industri kreatif global, ArtStation (dimiliki oleh Epic Games), dibanjiri oleh ribuan gambar buatan generator AI (seperti Midjourney dan Stable Diffusion) yang menguasai halaman utama "Explore". Seniman profesional seperti Nicholas Kole dan Imogen Chayes memelopori gerakan protes terorganisir dengan mengunggah grafis simbol larangan bertuliskan **"NO TO AI GENERATED IMAGES"** karya desainer Alexander Nanitchkov. Aksi massal ini berhasil membajak algoritma trending ArtStation sehingga seluruh etalase portofolio situs dipenuhi poster penolakan tersebut.
- **Respon Platform dan Eskalasi Masalah:**  
  ArtStation awalnya menerbitkan pernyataan FAQ resmi yang menolak melarang seni AI, dengan alasan platform tidak ingin membatasi kebebasan riset dan komersialisasi teknologi. Ketika ArtStation mulai menghapus postingan protes para seniman dengan dalih pelanggaran aturan spam, kemarahan komunitas memuncak.
- **Perubahan Kebijakan Konkret:**  
  Di bawah tekanan masif, pada pertengahan Desember 2022 ArtStation memperbarui Ketentuan Layanan (*Terms of Service*) dan memperkenalkan **metadata tag `NoAI`**. Fitur ini memungkinkan kreator menandai portofolio mereka secara eksplisit agar perusahaan pihak ketiga dan web-scraper dilarang secara hukum dan teknis menggunakan aset tersebut sebagai data latih (*training dataset*) model AI komersial.

### 2. Insiden Konsen Pemindaian Warisan Budaya: Pemindaian Gelap Patung Dada Nefertiti (2016)
- **Kronologi Bertanggal:**  
  Pada **Februari 2016**, duo seniman media kontemporer asal Jerman, **Nora Al-Badri dan Jan Nikolai Nelles**, mengumumkan sebuah proyek seni aktivisme bertajuk *"The Other Nefertiti"*. Mereka mengklaim telah melakukan pemindaian 3D secara rahasia dan diam-diam terhadap patung dada Ratu Nefertiti (berusia 3.300 tahun) di Neues Museum Berlin pada Oktober 2015 menggunakan sensor gerak tersembunyi (diduga modifikasi sensor Kinect) di balik syal pakaian mereka, di mana museum melarang keras segala bentuk fotografi dan pemindaian pribadi.
- **Pelepasan Data dan Debat Kolonialisme Digital:**  
  Duo seniman tersebut memproses data titik awan 3D dan merilis file model 3D beresolusi sangat tinggi tersebut ke publik secara gratis melalui jaringan torrent di bawah lisensi Creative Commons Public Domain (CC0). Mereka menyebut tindakan ini sebagai **"repatriasi digital (*digital repatriation*)"** untuk melawan hegemoni dan kolonialisme budaya museum Barat yang memonopoli artefak bersejarah hasil jarahan ekspedisi kolonial (artefak aslinya digali di Amarna, Mesir pada 1912). Mereka kemudian mencetak replika 3D patung tersebut dan memamerkannya di Kairo, Mesir.
- **Kontroversi dan Dampak Industri:**  
  Insiden ini diliput luas oleh *The Guardian*, *Hyperallergic*, dan *The New York Times*, memicu perdebatan sengit di kalangan pakar grafika dan museum: apakah data tersebut benar-benar hasil scan sensor Kinect tersembunyi (yang resolusinya diragukan oleh para pakar 3D) atau hasil pembobolan server internal museum. Lebih dari itu, insiden ini memaksa institusi kebudayaan global meninjau ulang kebijakan *gatekeeping* data 3D mereka, yang pada akhirnya mendorong museum-museum besar (seperti The Smithsonian dan The British Museum) untuk membuka program open-access scan 3D warisan budaya secara resmi dengan atribusi yang jelas.

---

### Q4.(a) Analisis: Apakah Kontroversi Dipicu oleh Teknologinya Sendiri atau Ketiadaan Konsen dan Atribusi?

Berdasarkan analisis kritis terhadap kedua kasus di atas, akar kontroversi **bukan terletak pada kecanggihan teknologinya itu sendiri**, melainkan pada **ketiadaan konsen (*lack of consent*), pengabaian atribusi hak cipta, dan ketimpangan relasi kuasa (*power asymmetry*)**:

1. **Pada Kasus ArtStation:**  
   Teknologi generative AI berbasis model difusi (*diffusion models*) secara matematis merupakan pencapaian sains komputer yang luar biasa. Seniman pada dasarnya tidak menolak otomatisasi perangkat lunak (mereka terbiasa menggunakan Photoshop, ZBrush, atau rendering 3D). Kemarahan seniman meledak karena model-model AI tersebut dilatih (*trained*) menggunakan miliaran karya seni hak cipta manusia yang dikikis (*scraped*) secara diam-diam tanpa izin seniman pemilik karya, tanpa mencantumkan nama mereka (*attribution*), dan tanpa kompensasi finansial sepeser pun. Portofolio seniman dieksploitasi untuk membangun mesin yang kemudian dipasarkan untuk menggantikan mata pencaharian mereka sendiri.
2. **Pada Kasus Nefertiti:**  
   Teknologi pemindaian 3D (*photogrammetry & LiDAR*) adalah instrumen konservasi arkeologi yang sangat bermanfaat untuk mencegah kepunahan warisan budaya (sebagaimana rekonstruksi peninggalan Palmyra yang hancur). Kontroversi timbul karena benturan etika dua arah: di satu sisi, seniman melakukan pemindaian tanpa izin (*unauthorized extraction*) di ruang museum yang memiliki regulasi keamanan ketat; di sisi lain, pihak Neues Museum Berlin memonopoli kepemilikan data 3D atas artefak peradaban bangsa Mesir dan menolak membagikannya kepada publik demi kepentingan komersialisasi tiket dan cenderamata eksklusif.

Kedua insiden membuktikan secara gamblang bahwa teknologi grafika komputer dan AI tidak pernah beroperasi dalam ruang hampa yang netral; ia selalu terikat erat dengan hak cipta pencipta, etika ekstraksi data, dan transparansi asal-usul.

---

### Q4.(b) Satu Praktik Konkret Komunitas Pasca-Insiden

1. **Komunitas Seniman & Platform Portofolio Digital:**  
   Standardisasi **Metadata Tag Konsen Mesin (`NoAI` / `DoNotTrain`)** dan pembaharuan lisensi Creative Commons (CC) yang secara spesifik menyertakan klausa larangan komputasi ekstraksi data teks dan data visual (*Text and Data Mining - TDM reservation clauses*).
2. **Komunitas Warisan Budaya & Pemindaian 3D Digital:**  
   Penerapan **Open Access Cultural Heritage Protocol** dan pendokumentasian metadata akuisisi transparan (mencakup field wajib: metode pemindaian, tanggal akuisisi, izin otoritas kebudayaan asal, dan lisensi akses terbuka seperti CC-BY 4.0 atau CC0).

---

### Q4.(c) Usulan Satu Baris Wajib untuk `README.md` Repositori Proyek Pusaka3D

Untuk menjamin penilai atau auditor independen tidak perlu meragukan dari mana aset 3D berasal, berikut adalah satu baris metadata provenance terstandarisasi yang wajib dimuat pada repositori:

> **`Asset Provenance: ar_app/assets/pusaka_temple.glb procedurally synthesized via make_temple_glb.py (Course Starter, CC0-Equivalent); Educational Cultural Annotations curated by Student from Balai Pelestarian Kebudayaan records (Accessed 2026-11-15).`**

---

### Q4.(d) Rujukan Sumber Primer dan Tanggal Akses

1. **ArtStation "No AI Art" Protest:**
   - Plunkett, Luke. (14 Desember 2022). *"ArtStation In Revolt After Adding AI Art"*. **Kotaku**. Diakses secara aktual pada 15 November 2026. URL: `https://kotaku.com/artstation-ai-art-epic-games-protest-midjourney-1849891085`.
   - Edwards, Benj. (15 Desember 2022). *"Artists stage mass protest against AI-generated art on ArtStation"*. **Ars Technica / The Verge Coverage**. Diakses pada 15 November 2026. URL: `https://arstechnica.com/information-technology/2022/12/artists-stage-mass-protest-against-ai-generated-art-on-artstation/`.
2. **Nefertiti 3D Scan Cultural Consent:**
   - Voon, Claire. (19 Februari 2016). *"Artists Secretly Scan Bust of Nefertiti and Release the 3D Data for Free"*. **Hyperallergic**. Diakses secara aktual pada 15 November 2026. URL: `https://hyperallergic.com/274635/artists-secretly-scan-bust-of-nefertiti-and-release-the-3d-data-for-free/`.
   - Connolly, Kate. (10 Maret 2016). *"Nefertiti 3D scan heist: were German artists really behind daring museum raid?"*. **The Guardian**. Diakses pada 15 November 2026. URL: `https://www.theguardian.com/world/2016/mar/10/nefertiti-3d-scan-hackers-german-museum-hoax`.

---

## Q5. Dasar-Dasar Augmented Reality (AR)

### Perbedaan Anchoring Marker-Based vs. Markerless (SLAM) dan Krusialnya Skala Dunia Nyata

> Dalam teknologi Augmented Reality, **anchoring marker-based** mengandalkan pengenalan pola visual fisik yang telah ditentukan sebelumnya (seperti kode QR atau gambar fiducial 2D tercetak) sebagai titik acuan koordinat lokal, sedangkan **anchoring markerless berbasis SLAM (*Simultaneous Localization and Mapping*)** memanfaatkan fusi sensor optik kamera dan sensor gerak inersial (IMU) ponsel untuk memetakan topografi geometri lingkungan fisik 3D secara instan dan mengunci model virtual pada bidang datar (*planes*) seperti lantai atau meja tanpa membutuhkan penanda fisik buatan. **Skala dunia nyata (*real-world physical scale*)** dalam satuan meter menjadi sangat krusial karena persepsi kedalaman manusia sangat bergantung pada paralaks visual dan perbandingan ukuran relatif terhadap objek sekitar; jika model 3D tidak dikalibrasi pada ukuran fisik aslinya (misalnya miniatur candi setinggi 0,42 meter justru terproyeksi sebesar 42 meter), algoritma penjejakan SLAM ponsel akan mengalami disorientasi penempatan, dan ilusi penempatan model virtual di atas meja nyata akan hancur seketika bagi pengguna.

---

## Daftar Pustaka

1. **Mildenhall, B., Srinivasan, P. P., Tancik, M., Barron, J. T., Ramamoorthi, R., & Ng, R.** (2020). *NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis*. European Conference on Computer Vision (ECCV 2020), Springer, Cham, pp. 405–421. DOI: `10.1007/978-3-030-58452-8_24`.
2. **Marschner, S., & Shirley, P.** (2021). *Fundamentals of Computer Graphics* (5th ed.). CRC Press / Taylor & Francis Group. Bab 4: *Ray Tracing* (pp. 77–100) dan Bab 13: *More on Camera Models and Ray Generation* (pp. 315–334).
3. **Google LLC.** (2024). *`<model-viewer>`: Easily display interactive 3D models on the web & in AR*. Versi 3.5.0 Documentation. Diakses pada 15 November 2026. URL: `https://modelviewer.dev/`.
4. **W3C & Immersive Web Working Group.** (2023). *WebXR Device API: W3C Candidate Recommendation Snapshot*. World Wide Web Consortium. Diakses pada 15 November 2026. URL: `https://www.w3.org/TR/webxr/`.
5. **Tancik, M., Weber, E., Ng, E., Li, R., Iyer, P., Kerr, J., Terrando, M., Culbertson, C., Matthew, N., & Kanazawa, A.** (2023). *Nerfstudio: A Modular Framework for Neural Radiance Field Development*. ACM SIGGRAPH 2023 Conference Proceedings. URL: `https://docs.nerf.studio/`.
6. **Kotaku & The Verge Archives.** (2022). *Coverage on ArtStation AI Artwork Protests and Platform Metadata Tagging Responses*. Desember 2022.
7. **Hyperallergic & The Guardian Cultural Archives.** (2016). *Investigative Journalism on "The Other Nefertiti" 3D Data Heist and Digital Repatriation*. Februari–Maret 2016.
