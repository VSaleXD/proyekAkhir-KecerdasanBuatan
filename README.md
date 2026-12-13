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

## Menjalankan notebook

Buka notebook ini di Jupyter atau VS Code, pilih kernel Python, lalu jalankan
semua sel dari atas ke bawah. Notebook hanya menggunakan pustaka standar Python
dan membaca berkas skenario yang disertakan di folder dataset.

## Model CSP

- **Variabel:** satu variabel untuk setiap mata kuliah (`MK1`–`MK6`).
- **Domain:** pasangan ruang dan slot waktu yang memenuhi kapasitas kelas.
- **C1:** dua mata kuliah tidak boleh memakai ruang dan slot yang sama.
- **C2:** dua mata kuliah dengan peserta bersama tidak boleh berlangsung di slot
  waktu yang sama.
- **C3:** kapasitas ruang harus cukup untuk seluruh peserta mata kuliah.

Solver membandingkan urutan variabel tetap dengan MRV. Hasilnya diperiksa
kembali terhadap hard constraints; jumlah assignment, backtrack, dan waktu
eksekusi dicatat untuk setiap skenario.

## Data dan cara membuat ulang

Data bersifat sintetis (seed 2026), bukan jadwal resmi IPB University, dan hanya
digunakan untuk tujuan akademik. Ada empat skenario: `mudah`, `padat`,
`konflik_tinggi`, dan `tanpa_solusi`.

Berkas data tersedia di `dataset_csp_kelompok9/CSP AI Project/data/`. Untuk
membuatnya ulang, jalankan:

```bash
cd "dataset_csp_kelompok9/CSP AI Project"
python generate_dataset.py
```

## Referensi

- AIMA Python, CSP: https://aimacode.github.io/aima-python/csp.html
