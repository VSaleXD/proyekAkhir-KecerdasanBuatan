# Dataset Sintetis Penjadwalan CSP - Kelompok 9 (KOM1327)

- **Jenis:** dataset sintetis buatan kelompok, bukan jadwal resmi IPB. Jumlah peserta,
  kapasitas ruang, dan relasi peserta adalah asumsi simulasi. Hanya untuk tujuan akademik.
- **Pembangkit:** `generate_dataset.py` (+ `csp_data.py`), Python bawaan tanpa library tambahan.
- **Random seed:** `2026`. Seed tiap skenario = `"2026-<nama_skenario>"`. Menjalankan ulang
  menghasilkan berkas yang identik.

## Cara membuat ulang
    python generate_dataset.py

## Alur pembentukan data
1. Skenario menetapkan jumlah peserta tiap MK dan desain konflik.
2. ID peserta anonim (`S####`) dibangkitkan dengan seed sehingga |Pi| = ni.
3. Konflik dihitung otomatis dari irisan ID peserta (Pi irisan Pj tidak kosong).
4. Domain dibentuk otomatis: Di = {(r,t) | cap(r) >= ni} (node consistency untuk C3).
5. Validasi otomatis; hasil lengkap ada di `metadata.json`.

## Berkas
| Berkas | Isi |
|---|---|
| `rooms.csv`, `timeslots.csv` | 3 ruang (kapasitas 30/50/80), 5 slot waktu |
| `courses_<skenario>.csv` | MK1-MK6 + jumlah peserta |
| `enrollment_<skenario>.csv` | relasi peserta-MK (student_id, course_id), ID anonim |
| `conflicts_<skenario>.csv` | pasangan MK konflik + jumlah peserta bersama |
| `domains_<skenario>.csv` | domain awal tiap MK (course, room, slot) |
| `scenario_<skenario>.json` | gabungan semuanya: input utama untuk solver |
| `metadata.json` | seed, ringkasan, dan hasil seluruh cek validasi |

## Ringkasan skenario
| Skenario | Peserta unik | Pasangan konflik | Klik terbesar | Jumlah solusi valid |
|---|---|---|---|---|
| mudah | 214 | 3 | 2 | 304000 |
| padat | 289 | 8 | 3 | 12360 |
| konflik_tinggi | 206 | 13 | 5 | 8640 |
| tanpa_solusi | 225 | 15 | 6 | 0 |
| tanpa_solusi_ruang | 246 | 14 | 5 | 0 |

Skenario `tanpa_solusi`: satu peserta mengambil keenam MK, sehingga 6 MK harus berada di slot
berbeda padahal hanya ada 5 slot (klik 6 > 5 slot), jadi solusi mustahil.

## Constraint (mengikuti proposal)
- C1: untuk i != j, (ruang_i, slot_i) != (ruang_j, slot_j)
- C2: jika Pi irisan Pj tidak kosong, maka slot_i != slot_j
- C3: kapasitas ruang MKi >= ni (unary, sudah dijamin domain)
- Solusi = penugasan lengkap yang memenuhi C1-C3. Preferensi (soft) tidak dimodelkan.

## Memakai data di notebook
    from csp_data import load_scenario, validate_schedule
    sc = load_scenario("padat", "data")
    sc["domains"]["MK1"]      # [('R2','T1'), ...]
    validate_schedule({"MK1": ("R2","T1")}, sc)   # cek C1/C2/C3 + kelengkapan

## Batasan
Satu sesi per MK; constraint dosen tidak dimodelkan; kesimpulan terbatas pada instansi yang diuji.
