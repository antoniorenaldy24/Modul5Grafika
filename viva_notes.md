# Catatan Persiapan Sidang Lisan (Viva Notes) — Praktikum Modul 5

Dokumen ini disusun untuk membantu pemahaman mendalam atas kode, keputusan arsitektur, derivasi matematis, dan walk-through commit repositori.

---

## 1. Peta Pertanyaan Kunci Dosen & Konsep Inti

### Q: Mengapa fungsi aktivasi softplus digunakan untuk $\sigma$ dan sigmoid untuk $c$?
- **Jawaban:**
  - $\sigma$ (densitas volumetrik) secara fisis merepresentasikan laju penyerapan/pemancaran materi per satuan jarak dan **harus non-negatif** ($\sigma \ge 0$). Jika $\sigma < 0$, opasitas $\alpha = 1 - e^{-\sigma \delta}$ bernilai negatif, menyebabkan transmittance $T_{i+1} = T_i (1 - \alpha_i) > T_i$, yang berarti cahaya "bertambah" secara tidak fisis dan pembobotan warna melampaui rentang konveks. Fungsi $\text{softplus}(x) = \ln(1 + e^x)$ memetakan nilai riil bebas $(-\infty, \infty)$ secara mulus ke $(0, \infty)$ dengan turunan terdiferensiasi $\text{sigmoid}(x)$.
  - $c$ (warna RGB) harus berada dalam batas valid $[0, 1]$. Fungsi $\text{sigmoid}(x) = \frac{1}{1 + e^{-x}}$ membatasi rentang ke $(0, 1)$ dengan turunan analitik sederhana $\sigma'(x) = \sigma(x)(1 - \sigma(x))$.
  - Pendekatan ini adalah reparameterisasi parameter tak terbatasi melalui aktivasi diferensiabel, menjaga optimizer gradient descent bergerak bebas tanpa proyeksi ad-hoc.

### Q: Apa yang terjadi jika model/adegan memiliki lubang yang dapat ditembus ray sampai tembus ke belakang?
- **Jawaban:**
  - Di sepanjang ray yang melintasi lubang/ruang hampa, nilai densitas voxel adalah $\sigma \approx 0$, sehingga $\alpha_i = 1 - e^0 = 0$.
  - Akibatnya, transmittance tidak pernah berkurang ($T_i = 1$ untuk seluruh $i$), bobot tiap sampel $w_i = T_i \alpha_i = 0$, dan transmittance akhir $T_N = 1$.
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
  - Sudut 190° berada di sisi berlawanan objek (novel view sejati) yang tidak pernah terlihat oleh kedua kamera latih. Menguji pada 190° membongkar terjadinya fenomena *floaters / shape collapse*, di mana model 2-view menghasilkan PSNR buruk (9.30 dB) meskipun PSNR latihnya tampak tinggi (21.03 dB).

---

## 2. Peta Commit Penting (Walk-Through)
- `bd88701`: chore: import starter Module5 (unmodified) — Garis awal pemisah antara kode instruktur dan kode mahasiswa.
- *(Commit lanjutan akan dicatat secara berurutan selama pengerjaan Fase 2 s.d. 7)*.
