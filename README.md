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
├── assets/                     # gambar untuk README
├── dataset_csp_kelompok9/
│   ├── generate_dataset.py     # pembangkit dataset sintetis
│   ├── csp_data.py             # fungsi bantu data dan validator
│   └── data/                   # berkas skenario (CSV dan JSON)
├── otomatisPenjadwalan.ipynb   # notebook utama
└── README.md
```

## Menjalankan notebook

Buka notebook ini di Jupyter atau VS Code, pilih kernel Python, lalu jalankan
semua sel dari atas ke bawah. Notebook mencari folder `dataset_csp_kelompok9/data`
secara otomatis dari folder kerja ke atas, sehingga path tidak perlu diatur manual.

Solver dan validator hanya memakai pustaka standar Python. Simulasi di bagian
akhir memakai `IPython.display` (sudah tersedia di Jupyter dan VS Code) dan
memuat font dari Google Fonts; tanpa koneksi internet, simulasi tetap berjalan
dengan font cadangan.

## Model CSP

Formulasi ditulis sebagai ⟨X, D, C⟩.

- **Variabel:** satu variabel untuk setiap mata kuliah (`MK1`–`MK6`), bernilai
  pasangan `(ruang, slot)`.
- **Domain:** pasangan ruang dan slot waktu yang memenuhi kapasitas kelas.
- **C1 (bentrok ruang):** dua mata kuliah tidak boleh memakai ruang dan slot yang sama.
- **C2 (bentrok peserta):** dua mata kuliah dengan peserta bersama tidak boleh
  berlangsung di slot waktu yang sama.
- **C3 (kapasitas):** kapasitas ruang harus cukup untuk seluruh peserta mata kuliah.
  C3 sudah dijamin oleh penyaringan domain dan tetap diperiksa ulang oleh validator.

Solver membandingkan urutan variabel tetap dengan MRV. Hasilnya diperiksa
kembali terhadap hard constraints; jumlah node, assignment, backtrack, dan waktu
eksekusi dicatat untuk setiap skenario. Forward checking tidak digunakan.

## Data dan cara membuat ulang

Data bersifat sintetis (seed 2026), bukan jadwal resmi IPB University, dan hanya
digunakan untuk tujuan akademik. Ada lima skenario:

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

Perintah ini menimpa isi folder `data` dengan hasil yang identik karena seed tetap.

## Simulasi

Bagian akhir notebook berisi simulasi graf konflik dan jalur backtracking untuk
kelima skenario dan kedua strategi. Simulasi menampilkan langkah pencarian satu
per satu, tabel jadwal ruang × slot, dan counter backtrack.

## Referensi

- AIMA Python, CSP: https://aimacode.github.io/aima-python/csp.html