# Prediksi Oklusi Hotspot Pusaka3D AR Explainer (Sebelum Uji)

> **Catatan Integritas:** Dokumen ini ditulis dan di-commit ke repositori Git **sebelum** pelaksanaan pengujian oklusi otomatis maupun manual dilakukan, sesuai instruksi SSOT Modul 5 Bagian 8D (Lab 3.2).  
> **Penanda:** `⚠ KONFIRMASI PENGGUNA` (Dapat ditinjau dan disesuaikan oleh pengguna sebelum verifikasi final).

---

## 1. Hipotesis & Prediksi Bagian Model Paling Sulit di-Occlusion-Cull

Berdasarkan analisis geometri model `pusaka_temple.glb` dan parameter kamera awal (`camera-orbit="35deg 75deg 1.2m"`):

- **Hotspot yang Diprediksi Paling Sulit Di-occlude dengan Benar:**  
  **`hotspot-relief` (Relief Panel)** dan **`hotspot-body` (Tubuh Candi)**.

- **Alasan Geometris & Mekanisme Kegagalan yang Diprediksi:**
  1. **Posisi Menempel pada Dinding (+Z) dengan Overhang Atap:**  
     Panel relief terletak pada koordinat $(0.05, 0.12, 0.094)$ dengan normal menghadap ke $+Z$ $(0, 0, 1)$. Di atas tubuh candi terdapat struktur atap (*roof*) berukuran $0.16 \times 0.08 \times 0.16\text{ m}$ yang menjorok keluar (*overhang*) melampaui bidang tubuh candi ($0.14\text{ m}$). Ketika kamera diputar ke sudut elevasi tinggi (kemiringan $75^\circ$) atau sudut samping oblique ($70^\circ$–$110^\circ$), tonjolan tepi atap secara geometris mulai menutupi permukaan relief.
  2. **Diskrepansi Antara Titik Anchor Tunggal vs. Ukuran Tombol Layar (28 px):**  
     Algoritma visibilitas `<model-viewer>` melakukan penembakan sinar (*raycast depth test*) dari kamera hanya ke **satu titik koordinat tunggal** (`data-position`). Namun di layar 2D, tombol hotspot dirender sebagai lingkaran UI berdiameter $28\text{ px}$. Ketika titik jangkar baru saja tertutup oleh tepian sudut geometri tubuh candi, sebagian piringan tombol UI (28 px) diprediksi masih akan terlihat "melayang" (*popping / halo artifact*) di udara melewati siluet model sebelum atribut oklusi berubah.
  3. **Perilaku Transisi pada Sudut Membelakangi ($180^\circ$–$235^\circ$):**  
     Ketika kamera memandang dari sisi belakang (azimuth $> 180^\circ$), normal relief $(0, 0, 1)$ sepenuhnya membelakangi kamera ($\mathbf{n} \cdot \mathbf{v} < 0$). Pada kondisi ini, model-viewer seharusnya memicu penonaktifan visibilitas (atau reduksi opasitas ke 0.25). Pertanyaan kritis yang diuji adalah: apakah hotspot benar-benar disembunyikan sepenuhnya dari interaksi klik atau hanya diredupkan?

---

## 2. Parameter Rencana Uji Empiris
Pengujian akan memutar sudut kamera `camera-orbit` secara berurutan pada sudut-sudut kunci:
- Sudut 1: `35deg 75deg 1.2m` (Tampak depan default — seluruh hotspot depan terlihat).
- Sudut 2: `90deg 75deg 1.2m` (Tampak samping kanan — relief diuji pada sudut tegak lurus/glancing).
- Sudut 3: `180deg 75deg 1.2m` (Tampak belakang — relief dan bagian depan seharusnya terhalang total).
- Sudut 4: `215deg 75deg 1.2m` (Tampak belakang-kiri diagonal).

Hasil aktual pengujian dan rekonsiliasi terhadap hipotesis ini akan dicatat secara objektif pada Laporan Analisis tanpa mengubah teks prediksi ini.
