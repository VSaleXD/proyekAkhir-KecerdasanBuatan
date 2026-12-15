
import itertools
import json
import os


# domain
def build_domains(courses, rooms, slots):
    """Di = {(r, t) | cap(r) >= ni}  (node consistency untuk C3)."""
    return {
        c["course_id"]: [
            (r["room_id"], t["slot_id"])
            for r in rooms for t in slots
            if r["capacity"] >= c["enrollment"]
        ]
        for c in courses
    }


# konflik
def compute_conflicts(students):
    """Konflik otomatis dari irisan ID peserta: Pi irisan Pj tidak kosong.
    students: {course_id: set(student_id)}  ->  {(a, b): jumlah_peserta_bersama}"""
    out = {}
    for a, b in itertools.combinations(sorted(students), 2):
        shared = students[a] & students[b]
        if shared:
            out[(a, b)] = len(shared)
    return out


def max_clique_size(course_ids, pairs):
    """Ukuran klik terbesar pada graf konflik (brute force, cukup untuk 6 simpul)."""
    edges = {frozenset(p) for p in pairs}
    best = 1
    for k in range(2, len(course_ids) + 1):
        for sub in itertools.combinations(course_ids, k):
            if all(frozenset(p) in edges for p in itertools.combinations(sub, 2)):
                best = k
                break
    return best


# validator
def validate_schedule(schedule, scenario):
    """Validator otomatis jadwal.
    schedule : {course_id: (room_id, slot_id)}  (boleh parsial)
    scenario : dict hasil load_scenario()
    Mengembalikan pelanggaran C1/C2/C3 + status kelengkapan + valid/tidak."""
    cap = {r["room_id"]: r["capacity"] for r in scenario["rooms"]}
    enroll = {c["course_id"]: c["enrollment"] for c in scenario["courses"]}
    students = {c: set(v) for c, v in scenario["students"].items()}
    ids = list(enroll)

    placed = [c for c in ids if c in schedule]
    missing = [c for c in ids if c not in schedule]
    c1, c2, c3 = [], [], []
    for a, b in itertools.combinations(placed, 2):
        if tuple(schedule[a]) == tuple(schedule[b]):
            c1.append((a, b))
        if schedule[a][1] == schedule[b][1] and students[a] & students[b]:
            c2.append((a, b))
    for c in placed:
        if cap[schedule[c][0]] < enroll[c]:
            c3.append(c)

    n_viol = len(c1) + len(c2) + len(c3)
    return {"complete": not missing, "missing": missing,
            "C1": c1, "C2": c2, "C3": c3,
            "n_violations": n_viol,
            "valid": (not missing) and n_viol == 0}


# loader
def load_scenario(name, data_dir="data"):
    """Baca data/scenario_<name>.json. Domain dikembalikan sebagai list of tuple."""
    with open(os.path.join(data_dir, f"scenario_{name}.json"), encoding="utf-8") as f:
        sc = json.load(f)
    sc["domains"] = {c: [tuple(v) for v in vals] for c, vals in sc["domains"].items()}
    return sc