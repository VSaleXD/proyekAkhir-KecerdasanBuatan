<p align="center">
  <img src="assets/CSP.png" alt="Ilustrasi Constraint Satisfaction Problem" width="280">
</p>

# Penjadwalan Otomatis Menggunakan CSP

Proyek akhir Kecerdasan Buatan (KOM1327), Kelompok 9. Notebook ini memodelkan
penjadwalan mata kuliah sebagai **Constraint Satisfaction Problem (CSP)** dan
membandingkan backtracking standar dengan pemilihan variabel **Minimum Remaining
Values (MRV)**.

## Anggota dan pembagian peran

| Anggota | NIM | Bagian | Peran |
|---|---|---:|---|
| Azizah Az-Zahra | M0403241048 | A | Formulasi masalah, tinjauan metode, dan perancangan eksperimen |
| Mirabel Nasywa Rajendraputri | M0403241067 | B | Pengumpulan/persiapan data dan representasi input |
| Mochamad Aleandre Moulidouane | M0403241105 | C | Implementasi algoritme utama, pengujian, dan reproduksibilitas |
| Kemas Adirangga Nayar | M0403241043 | D | Evaluasi, visualisasi, analisis hasil, dan integrasi dokumentasi |

## Struktur folder

```text
proyekAkhir/
├── assets/
│   └── CSP.png
├── dataset_csp_kelompok9/
│   ├── data/                   # skenario, domain, konflik, dan metadata (CSV/JSON)
│   ├── csp_data.py             # fungsi bantu data dan validator
│   └── generate_dataset.py     # pembangkit dataset sintetis
├── docs/                       # dokumen pendukung proyek
│   ├── Log_Kontribusi.pdf
│   ├── PPT FINAL PROJEK AI.pptx
│   └── PROYEK AKHIR AI_KELOMPOK 9 P1.pdf
├── dokumentasi/                # tabel dan grafik hasil eksperimen
│   ├── Gambar_6.1_Perbandingan_assignment.png
│   ├── Gambar_6.2_Median_waktu_eksekusi.png
│   ├── README.txt
│   └── Tabel_*.csv
├── dataset.html
├── hasil_visualisasi_csp.html  # visualisasi interaktif mandiri
├── otomatisPenjadwalan.ipynb   # notebook utama
└── README.md
```

## Menjalankan notebook

Buka notebook ini di Jupyter atau VS Code, pilih kernel Python, lalu jalankan
semua sel dari atas ke bawah. Notebook mencari folder `dataset_csp_kelompok9/data`
secara otomatis dari folder kerja ke atas, sehingga path tidak perlu diatur manual.

Solver dan validator hanya memakai pustaka standar Python. Simulasi di bagian
akhir memakai `IPython.display` (sudah tersedia di Jupyter dan VS Code); tanpa koneksi internet, simulasi tetap berjalan

## Model CSP

Formulasi CSP ditulis sebagai ⟨X, D, C⟩.

- **Variabel:** `X = {MK1, MK2, MK3, MK4, MK5, MK6}` dengan `Xᵢ = (ruang(i), slot(i))`, yaitu jadwal mata kuliah MKᵢ.
- **Domain:** setiap nilai adalah pasangan ruang dan slot waktu yang memenuhi kapasitas ruang: `D(i) = {(r, t) | kapasitas(r) ≥ peserta(i)}`.
- **C1 (bentrok ruang):** `∀ i ≠ j, (ruang(i), slot(i)) ≠ (ruang(j), slot(j))`. Dua mata kuliah yang berbeda tidak boleh menempati ruang yang sama pada slot waktu yang sama.
- **C2 (bentrok peserta):** `∀ i ≠ j, P(i) ∩ P(j) ≠ ∅ ⇒ slot(i) ≠ slot(j)`. Dua mata kuliah yang memiliki peserta bersama harus berada pada slot waktu berbeda.
- **C3 (kapasitas):** `∀ i, kapasitas(ruang(i)) ≥ peserta(i)`. Ruang harus cukup untuk seluruh peserta. Ini *unary constraint* yang sudah dijamin oleh `D(i)` dan tetap diperiksa ulang oleh validator.

Notebook membandingkan backtracking dengan urutan mata kuliah tetap dan backtracking dengan **Minimum Remaining Values (MRV)**, yaitu memilih variabel belum terjadwal yang saat itu memiliki nilai legal paling sedikit. Forward checking tidak digunakan.

## Data dan cara membuat ulang

Ada lima skenario:

| Skenario | Solusi | Keterangan |
|---|---|---|
| `mudah` | Ada | Kapasitas longgar dan konflik sedikit (3 pasangan). |
| `padat` | Ada | Beberapa mata kuliah hanya muat di R2/R3; 8 pasangan konflik. |
| `konflik_tinggi` | Ada | 13 pasangan konflik, *clique* terbesar 5, dan MK5 hanya muat di R3. Memicu backtracking. |
| `tanpa_solusi` | Tidak | Satu peserta mengambil keenam mata kuliah (*clique* 6 melebihi 5 slot). Penyebabnya konflik peserta. |
| `tanpa_solusi_ruang` | Tidak | *Clique* terbesar 5, tetapi MK6 terpaksa sekelas slot dengan MK5 dan keduanya hanya muat di R3. Penyebabnya kapasitas ruang. |

Berkas data ada di `dataset_csp_kelompok9/data`. Penjelasan setiap berkas tersedia
di `data/README_data.md`, yang dibuat otomatis oleh pembangkit. Untuk membuatnya
ulang, jalankan:

```bash
cd dataset_csp_kelompok9
python generate_dataset.py
```

## Simulasi

Bagian akhir notebook berisi simulasi graf konflik dan jalur backtracking untuk
kelima skenario dan kedua strategi. Simulasi menampilkan langkah pencarian satu
per satu dan tabel jadwal ruang × slot

## Referensi

- AIMA Python, CSP: https://aimacode.github.io/aima-python/csp.html