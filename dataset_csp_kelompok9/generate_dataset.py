import csv
import json
import os
import random

from csp_data import (build_domains, compute_conflicts, load_scenario,
                      max_clique_size, validate_schedule)

SEED = 2026
OUT = "data"
SHARED_RANGE = (2, 6)   

# master data
ROOMS = [
    {"room_id": "R1", "room_name": "Ruang 1", "capacity": 30},
    {"room_id": "R2", "room_name": "Ruang 2", "capacity": 50},
    {"room_id": "R3", "room_name": "Ruang 3", "capacity": 80},
]
SLOTS = [
    {"slot_id": "T1", "day": "Senin",  "start": "08:00", "end": "09:40"},
    {"slot_id": "T2", "day": "Senin",  "start": "10:00", "end": "11:40"},
    {"slot_id": "T3", "day": "Senin",  "start": "13:00", "end": "14:40"},
    {"slot_id": "T4", "day": "Selasa", "start": "08:00", "end": "09:40"},
    {"slot_id": "T5", "day": "Selasa", "start": "10:00", "end": "11:40"},
]
COURSE_NAMES = {
    "MK1": "Sistem Informasi",
    "MK2": "Kecerdasan Buatan",
    "MK3": "Analisis Algoritma",
    "MK4": "Komunikasi Data dan Jaringan Komputer",
    "MK5": "Sistem Operasi",
    "MK6": "Keamanan Informasi",
}
IDS = list(COURSE_NAMES)
clique5 = [(a, b) for i, a in enumerate(IDS[:5]) for b in IDS[i + 1:5]]
all_pairs = [(a, b) for i, a in enumerate(IDS) for b in IDS[i + 1:]]

# skenario
SCENARIOS = {
    "mudah": {
        "description": "Kapasitas relatif longgar, jumlah pasangan konflik sedikit.",
        "enrollment": {"MK1": 25, "MK2": 40, "MK3": 28, "MK4": 45, "MK5": 70, "MK6": 22},
        "edges": [("MK1", "MK2"), ("MK2", "MK3"), ("MK4", "MK5")],
        "mode": "pairs", "expect_solvable": True, "expect_clique": 2,
    },
    "padat": {
        "description": "Beberapa MK hanya dapat memakai sebagian ruangan (R2/R3), irisan peserta sedang.",
        "enrollment": {"MK1": 45, "MK2": 48, "MK3": 42, "MK4": 75, "MK5": 70, "MK6": 40},
        "edges": [("MK1", "MK2"), ("MK1", "MK3"), ("MK2", "MK3"), ("MK2", "MK4"),
                  ("MK3", "MK5"), ("MK4", "MK5"), ("MK5", "MK6"), ("MK4", "MK6")],
        "mode": "pairs", "expect_solvable": True, "expect_clique": 3,
    },
    "konflik_tinggi": {
        "description": "Lima MK membentuk clique (klik terbesar = 5) dan MK5 (55 peserta) hanya muat di R3; "
                       "urutan memicu backtracking, solusi tetap ada.",
        "enrollment": {"MK1": 48, "MK2": 48, "MK3": 48, "MK4": 30, "MK5": 55, "MK6": 30},
        "edges": [("MK1", "MK3"), ("MK1", "MK4"), ("MK1", "MK5"), ("MK1", "MK6"),
                  ("MK2", "MK4"), ("MK2", "MK5"), ("MK2", "MK6"),
                  ("MK3", "MK4"), ("MK3", "MK5"), ("MK3", "MK6"),
                  ("MK4", "MK5"), ("MK4", "MK6"), ("MK5", "MK6")],
        "mode": "pairs", "expect_solvable": True, "expect_clique": 5,
    },
    "tanpa_solusi": {
        "description": "Satu peserta mengambil keenam MK (clique 6 > 5 slot) sehingga solusi tidak ada.",
        "enrollment": {"MK1": 25, "MK2": 40, "MK3": 28, "MK4": 45, "MK5": 70, "MK6": 22},
        "edges": all_pairs,
        "mode": "universal", "expect_solvable": False, "expect_clique": 6,
    },
    "tanpa_solusi_ruang": {
        "description": "Klik terbesar 5 (= jumlah slot) dan hanya 2 MK butuh R3, tetapi kombinasi C2+C3+C1 "
                       "membuat solusi mustahil: MK6 terpaksa sekelas slot dengan MK5, keduanya hanya muat di R3.",
        "enrollment": {"MK1": 45, "MK2": 48, "MK3": 30, "MK4": 40, "MK5": 72, "MK6": 65},
        "edges": clique5 + [("MK1", "MK6"), ("MK2", "MK6"), ("MK3", "MK6"), ("MK4", "MK6")],
        "mode": "pairs", "expect_solvable": False, "expect_clique": 5,
        "cause": "ruang",
    },
}


# ID peserta anonim
def build_students(name, spec):
    """Bangun {course_id: set(student_id)} dengan |Pi| = ni tepat.
    - 'pairs'    : tiap pasangan konflik punya beberapa peserta yang mengambil kedua MK.
    - 'universal': tepat satu peserta mengambil keenam MK.
    Sisanya diisi peserta yang hanya mengambil satu MK."""
    rng = random.Random(f"{SEED}-{name}")      # seed deterministik per skenario
    n = spec["enrollment"]
    groups = []                                 # tiap grup = MK yang diambil seorang peserta
    if spec["mode"] == "universal":
        groups.append(tuple(n))
    else:
        for a, b in spec["edges"]:
            groups += [(a, b)] * rng.randint(*SHARED_RANGE)

    used = {c: sum(c in g for g in groups) for c in n}
    for c in n:
        assert used[c] <= n[c], f"{name}: peserta bersama {c} melebihi enrollment"
        groups += [(c,)] * (n[c] - used[c])

    ids = rng.sample(range(1, 10000), len(groups))   # ID anonim unik
    students = {c: set() for c in n}
    for sid, g in zip(ids, groups):
        for c in g:
            students[c].add(f"S{sid:04d}")
    return students


# solver sanity check
def solve_all(scenario):
    """Backtracking polos: hitung SEMUA solusi valid + simpan solusi pertama.
    Hanya untuk memverifikasi dataset."""
    ids = [c["course_id"] for c in scenario["courses"]]
    conf = {frozenset((x["course_a"], x["course_b"])) for x in scenario["conflicts"]}
    dom = scenario["domains"]
    count, first = 0, None

    def ok(c, v, asg):
        for c2, v2 in asg.items():
            if v2 == v:
                return False
            if v2[1] == v[1] and frozenset((c, c2)) in conf:
                return False
        return True

    def bt(i, asg):
        nonlocal count, first
        if i == len(ids):
            count += 1
            if first is None:
                first = dict(asg)
            return
        for v in dom[ids[i]]:
            if ok(ids[i], v, asg):
                asg[ids[i]] = v
                bt(i + 1, asg)
                del asg[ids[i]]

    bt(0, {})
    return count, first


# validasi otomatis
def verify(spec, sc):
    checks = []

    def add(label, ok, detail=""):
        checks.append({"check": label, "ok": bool(ok), "detail": detail})

    ids = [c["course_id"] for c in sc["courses"]]
    students = {c: set(v) for c, v in sc["students"].items()}

    add("struktur: 6 MK, 3 ruang, 5 slot, 15 kombinasi ruang-waktu",
        len(ids) == 6 and len(sc["rooms"]) == 3 and len(sc["timeslots"]) == 5
        and len(sc["rooms"]) * len(sc["timeslots"]) == 15)
    add("kapasitas ruang berbeda-beda",
        len({r["capacity"] for r in sc["rooms"]}) == len(sc["rooms"]))
    add("jumlah peserta unik per MK = enrollment rancangan",
        all(len(students[c["course_id"]]) == c["enrollment"] for c in sc["courses"]))
    add("ID peserta anonim berformat S####",
        all(len(s) == 5 and s[0] == "S" and s[1:].isdigit()
            for v in students.values() for s in v))

    derived = {tuple(sorted(p)) for p in compute_conflicts(students)}
    design = {tuple(sorted(p)) for p in spec["edges"]}
    add("konflik hasil irisan ID == desain konflik skenario", derived == design,
        f"{len(derived)} pasangan konflik")

    dom = sc["domains"]
    cap = {r["room_id"]: r["capacity"] for r in sc["rooms"]}
    enr = {c["course_id"]: c["enrollment"] for c in sc["courses"]}
    add("domain: tiap nilai memenuhi kapasitas (C3) dan maksimum 15 nilai",
        all(len(dom[c]) <= 15 and all(cap[r] >= enr[c] for r, _ in dom[c]) for c in ids))
    add("domain: tidak ada domain kosong sebelum pencarian",
        all(len(dom[c]) > 0 for c in ids))

    clique = max_clique_size(ids, derived)
    add(f"ukuran klik terbesar = {spec['expect_clique']}", clique == spec["expect_clique"],
        f"hasil {clique}")

    n_sol, first = solve_all(sc)
    add(f"solvabilitas sesuai rancangan (solvable={spec['expect_solvable']})",
        (n_sol > 0) == spec["expect_solvable"], f"{n_sol} solusi valid")
    if not spec["expect_solvable"] and spec.get("cause") != "ruang":
        add("ketiadaan solusi terbukti: klik terbesar > jumlah slot",
            clique > len(sc["timeslots"]))

    # uji validator pada jadwal benar dan jadwal yang sengaja dirusak
    if first:
        add("validator: solusi hasil pencarian dinyatakan valid",
            validate_schedule(first, sc)["valid"])
        bad = dict(first)
        bad["MK2"] = bad["MK1"]
        add("validator: mendeteksi pelanggaran C1",
            ("MK1", "MK2") in validate_schedule(bad, sc)["C1"])
        a, b = sorted(derived)[0]
        bad = dict(first)
        other_room = next(r["room_id"] for r in sc["rooms"] if r["room_id"] != first[a][0])
        bad[b] = (other_room, first[a][1])
        add("validator: mendeteksi pelanggaran C2",
            (a, b) in validate_schedule(bad, sc)["C2"])
        bad = dict(first)
        bad["MK5"] = ("R1", first["MK5"][1])
        add("validator: mendeteksi pelanggaran C3",
            "MK5" in validate_schedule(bad, sc)["C3"])
        bad = dict(first)
        del bad["MK6"]
        add("validator: mendeteksi jadwal tidak lengkap",
            not validate_schedule(bad, sc)["complete"])
    return checks, n_sol, clique


# tulis berkas
def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    write_csv(f"{OUT}/rooms.csv", ROOMS, ["room_id", "room_name", "capacity"])
    write_csv(f"{OUT}/timeslots.csv", SLOTS, ["slot_id", "day", "start", "end"])

    report, all_ok = {}, True
    for name, spec in SCENARIOS.items():
        students = build_students(name, spec)
        courses = [{"course_id": c, "course_name": COURSE_NAMES[c],
                    "enrollment": spec["enrollment"][c]} for c in IDS]
        conflicts = [{"course_a": a, "course_b": b, "n_shared_students": k}
                     for (a, b), k in compute_conflicts(students).items()]
        domains = build_domains(courses, ROOMS, SLOTS)

        sc = {
            "scenario": name, "description": spec["description"],
            "seed": f"{SEED}-{name}",
            "rooms": ROOMS, "timeslots": SLOTS, "courses": courses,
            "students": {c: sorted(v) for c, v in students.items()},
            "conflicts": conflicts,
            "domains": {c: [list(v) for v in vals] for c, vals in domains.items()},
            "constraints": {
                "C1": "untuk i != j, (ruang_i, slot_i) != (ruang_j, slot_j)",
                "C2": "jika peserta MKi dan MKj beririsan, maka slot_i != slot_j",
                "C3": "kapasitas ruang MKi >= jumlah peserta MKi (unary, dijamin domain)",
                "solusi": "penugasan LENGKAP (semua MK terjadwal) yang memenuhi C1-C3",
            },
            "expected_solvable": spec["expect_solvable"],
        }
        with open(f"{OUT}/scenario_{name}.json", "w", encoding="utf-8") as f:
            json.dump(sc, f, indent=2, ensure_ascii=False)
        write_csv(f"{OUT}/courses_{name}.csv", courses,
                  ["course_id", "course_name", "enrollment"])
        write_csv(f"{OUT}/enrollment_{name}.csv",
                  sorted(({"student_id": s, "course_id": c}
                          for c, v in students.items() for s in v),
                         key=lambda r: (r["student_id"], r["course_id"])),
                  ["student_id", "course_id"])
        write_csv(f"{OUT}/conflicts_{name}.csv", conflicts,
                  ["course_a", "course_b", "n_shared_students"])
        write_csv(f"{OUT}/domains_{name}.csv",
                  [{"course_id": c, "room_id": r, "slot_id": t}
                   for c, vals in domains.items() for r, t in vals],
                  ["course_id", "room_id", "slot_id"])

        # baca ulang dari JSON: pastikan berkas yang ditulis benar-benar terbaca dan valid
        loaded = load_scenario(name, OUT)
        checks, n_sol, clique = verify(spec, loaded)
        all_ok &= all(c["ok"] for c in checks)
        report[name] = {
            "n_students": len({s for v in students.values() for s in v}),
            "n_conflict_pairs": len(conflicts), "max_clique": clique,
            "n_valid_solutions": n_sol,
            "domain_sizes": {c: len(v) for c, v in domains.items()},
            "checks": checks,
        }

    with open(f"{OUT}/metadata.json", "w", encoding="utf-8") as f:
        json.dump({"seed": SEED, "shared_students_range_per_conflict_pair": SHARED_RANGE,
                   "n_courses": 6, "n_rooms": 3, "n_slots": 5,
                   "n_room_slot_combinations": 15,
                   "all_checks_passed": all_ok, "scenarios": report},
                  f, indent=2, ensure_ascii=False)
    write_readme(report)

    # ---- ringkasan di terminal
    print(f"Seed = {SEED} | 6 MK | 3 ruang | 5 slot | 15 kombinasi ruang-waktu\n")
    print(f"{'skenario':<16}{'peserta':>8}{'#konflik':>9}{'klik':>6}{'#solusi':>10}   domain awal")
    for n, r in report.items():
        print(f"{n:<16}{r['n_students']:>8}{r['n_conflict_pairs']:>9}{r['max_clique']:>6}"
              f"{r['n_valid_solutions']:>10}   {list(r['domain_sizes'].values())}")
    print("\nHasil validasi otomatis:")
    for n, r in report.items():
        bad = [c for c in r["checks"] if not c["ok"]]
        print(f"  {n:<16} {len(r['checks']) - len(bad)}/{len(r['checks'])} cek lolos")
        for c in bad:
            print(f"     [GAGAL] {c['check']} {c['detail']}")
    print("\nSEMUA VALIDASI LOLOS" if all_ok else "\nADA VALIDASI YANG GAGAL - periksa di atas")
    print(f"Berkas tersimpan di folder '{OUT}/'")
    if not all_ok:
        raise SystemExit(1)


def write_readme(report):
    rows = "\n".join(
        f"| {n} | {r['n_students']} | {r['n_conflict_pairs']} | {r['max_clique']} | {r['n_valid_solutions']} |"
        for n, r in report.items())
    txt = f"""# Dataset Sintetis Penjadwalan CSP - Kelompok 9 (KOM1327)

- **Jenis:** dataset sintetis buatan kelompok, bukan jadwal resmi IPB. Jumlah peserta,
  kapasitas ruang, dan relasi peserta adalah asumsi simulasi. Hanya untuk tujuan akademik.
- **Pembangkit:** `generate_dataset.py` (+ `csp_data.py`), Python bawaan tanpa library tambahan.
- **Random seed:** `{SEED}`. Seed tiap skenario = `"{SEED}-<nama_skenario>"`. Menjalankan ulang
  menghasilkan berkas yang identik.

## Cara membuat ulang
    python generate_dataset.py

## Alur pembentukan data
1. Skenario menetapkan jumlah peserta tiap MK dan desain konflik.
2. ID peserta anonim (`S####`) dibangkitkan dengan seed sehingga |Pi| = ni.
3. Konflik dihitung otomatis dari irisan ID peserta (Pi irisan Pj tidak kosong).
4. Domain dibentuk otomatis: Di = {{(r,t) | cap(r) >= ni}} (node consistency untuk C3).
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
{rows}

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
    validate_schedule({{"MK1": ("R2","T1")}}, sc)   # cek C1/C2/C3 + kelengkapan

## Batasan
Satu sesi per MK; constraint dosen tidak dimodelkan; kesimpulan terbatas pada instansi yang diuji.
"""
    with open(f"{OUT}/README_data.md", "w", encoding="utf-8") as f:
        f.write(txt)


if __name__ == "__main__":
    main()