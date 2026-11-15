# Catatan Persiapan Sidang Lisan (Viva Notes) — Praktikum Modul 5

Dokumen ini disusun untuk membantu pemahaman mendalam atas kode, keputusan arsitektur, derivasi matematis, dan walk-through commit repositori.

---

## 1. Peta Pertanyaan Kunci Dosen & Konsep Inti

### Q: Mengapa fungsi aktivasi softplus digunakan untuk $\sigma$ dan sigmoid untuk $c$?
- **Jawaban:**
  - $\sigma$ (densitas volumetrik) secara fisis merepresentasikan laju penyerapan/pemancaran materi per satuan jarak dan **harus non-negatif** ($\sigma \ge 0$). Jika $\sigma < 0$, opasitas $\alpha = 1 - e^{-\sigma \delta}$ bernilai negatif, menyebabkan transmitansi $T_{i+1} = T_i (1 - \alpha_i) > T_i$, yang berarti cahaya "bertambah" secara tidak fisis dan pembobotan warna melampaui rentang konveks. Fungsi $\text{softplus}(x) = \ln(1 + e^x)$ memetakan nilai riil bebas $(-\infty, \infty)$ secara mulus ke $(0, \infty)$ dengan turunan terdiferensiasi $\text{sigmoid}(x)$.
  - $c$ (warna RGB) harus berada dalam batas valid $[0, 1]$. Fungsi $\text{sigmoid}(x) = \frac{1}{1 + e^{-x}}$ membatasi rentang ke $(0, 1)$ dengan turunan analitik sederhana $\sigma'(x) = \sigma(x)(1 - \sigma(x))$.
  - Pendekatan ini adalah reparameterisasi parameter tak terbatasi melalui aktivasi diferensiabel, menjaga optimizer gradient descent bergerak bebas tanpa proyeksi ad-hoc.

### Q: Apa yang terjadi jika model/adegan memiliki lubang yang dapat ditembus ray sampai tembus ke belakang?
- **Jawaban:**
  - Di sepanjang ray yang melintasi lubang/ruang hampa, nilai densitas voxel adalah $\sigma \approx 0$, sehingga $\alpha_i = 1 - e^0 = 0$.
  - Akibatnya, transmitansi tidak pernah berkurang ($T_i = 1$ untuk seluruh $i$), bobot tiap sampel $w_i = T_i \alpha_i = 0$, dan transmitansi akhir $T_N = 1$.
  - Warna akhir piksel sepenuhnya ditentukan oleh suku latar $T_N \cdot c_\text{bg} = 1.0 \times c_\text{bg}$ (dalam NeRF toy berwarna putih $(1, 1, 1)$; dalam AR dunia nyata menampilkan pemandangan kamera ponsel).
  - Voxel kosong tidak menerima gradien signifikan dari piksel tersebut karena $\partial C / \partial \alpha_k \propto c_k - c_\text{bg}$.

### Q: Mengapa digunakan *reverse cumulative sum* dalam `backward_grid`?
- **Jawaban:**
  - Gradien terhadap $\alpha_k$ memiliki suku akumulatif yang merepresentasikan pengaruh oklusi terhadap seluruh sampel di belakangnya: $\sum_{i > k} w_i (c_i \cdot d_\text{image})$.
  - Menghitung jumlahan ini dengan nested loop manual membutuhkan waktu $O(N^2)$ per ray.
  - Dengan melakukan `cumsum` pada array terbalik (reverse order) lalu membalikkannya kembali, akumulasi sufiks dapat dihitung dalam satu operasi vektor $O(N)$, memberikan efisiensi tinggi pada komputasi batch NumPy.

### Q: Mengapa verifikasi gradien finite-difference menggunakan selisih tengah (central difference)?
- **Jawaban:**
  - Forward difference $\frac{L(p+\epsilon) - L(p)}{\epsilon}$ memiliki galat pemotongan $O(\epsilon)$.
  - Central difference $\frac{L(p+\epsilon) - L(p-\epsilon)}{2\epsilon}$ memiliki ekspansi deret Taylor yang menghilangkan suku orde ganjil, menghasilkan galat pemotongan jauh lebih kecil $O(\epsilon^2)$. Dengan $\epsilon = 10^{-4}$, galat teoretis berada di kisaran $10^{-8}$, memungkinkan toleransi numerik yang sangat ketat ($10^{-6}$), di mana hasil aktual mesin kita mencapai $4.89 \times 10^{-11}$.

### Q: Mengapa evaluasi model buggy 2-view dilakukan pada novel view 190° bukan 22.5°?
- **Jawaban:**
  - View latih model 2-view berada pada sudut 0° dan 20°. Sudut 22.5° hanya berjarak 2.5° dari view 20°, sehingga dapat diinterpolasi dengan mudah dan menutupi kegagalan rekonstruksi 3D.
  - Sudut 190° berada di sisi berlawanan objek (novel view sejati) yang tidak pernah terlihat oleh kedua kamera latih. Menguji pada 190° membongkar terjadinya fenomena *floaters / shape collapse*, di mana model 2-view menghasilkan PSNR buruk (9.35 dB) meskipun PSNR latihnya tampak tinggi (20.95 dB).

### Q: Apa yang terjadi saat skrip break-it dijalankan?
- **Jawaban:**
  - Pada `lab2_break_gradient.py`, suku akumulasi sufiks oklusi sengaja dihilangkan. Akibatnya, galat maksimum finite difference melonjak dari $4.89 \times 10^{-11}$ menjadi $0.191$ ($3.9 \times 10^9$ kali lipat). Hal ini membuktikan pengujian gradien memiliki gigi (*has teeth*) dan tidak lulus secara kebetulan.

---

## 2. Peta Commit Repositori (Git Walk-Through)

| Hash Commit | Judul / Pesan Commit | Penjelasan yang Disampaikan Mahasiswa saat Viva |
|---|---|---|
| `bd88701` | `chore: import starter Module5 (unmodified)` | Repositori dasar yang diimpor langsung dari `Module5_Code.zip` tanpa modifikasi apapun. Menjadi baseline pembanding. |
| `b04d7e5` | `docs: init project framework, decision log, changelog, and baseline evidence (Phase 1)` | Membangun kerangka folder bukti numerik, transkrip eksekusi awal mesin lokal pengguna, dan log keputusan awal. |
| `748829e` | `docs(prelim): complete Preliminary Study Q1-Q5 with derivations and incident analysis (Phase 2)` | Dokumen tugas pendahuluan lengkap (>5.000 kata) mencakup derivasi E1, E2, analisis fisis $\sigma < 0$, dan riset kasus ArtStation/Nefertiti. |
| `5276d70` | `docs: prediksi oklusi hotspot (sebelum uji)` | **Bukti urutan waktu:** Komitmen prediksi tertulis mengenai oklusi hotspot relief panel yang di-commit **sebelum** pengujian empiris dijalankan. |
| `aca61ee` | `feat(lab1-3): implement phone ray, scene extension, gradient break-it, pitfall sweeps, occlusion testing, and D3 fix` | Implementasi kode inti: ray ponsel, penambahan altar perwara pada adegan, skrip break-it, sapuan pitfall $\sigma_\text{raw}$ dan view ke-3, perbaikan D3 pada AR app, dan 20 unit test. |
