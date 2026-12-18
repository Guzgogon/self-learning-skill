#!/usr/bin/env python3
"""Indeks pustaka Skill dan deteksi pasangan yang kata kuncinya terlalu mirip.

Pemakaian:
    python scripts/skill_index.py <dir-pustaka>

Membaca setiap <dir-pustaka>/<nama>/SKILL.md, menampilkan tabel nama + deskripsi,
lalu menandai pasangan yang kata kuncinya terlalu mirip:
  - GABUNG: kata kuncinya nyaris sama, kandidat digabung menjadi satu Skill.
  - SEMPIT: pemicunya bertabrakan padahal kemampuannya berbeda, kandidat
    deskripsinya dipersempit.
Setiap pasangan yang ditandai diberi usulan kalimat pembeda.

Keluar dengan kode 2 bila direktori tidak valid. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

# Kata yang muncul di hampir semua deskripsi ("gunakan saat user menyebut ..."),
# jadi tidak membedakan satu Skill dari yang lain. Nama tool dan topik tetap masuk.
STOPWORDS = frozenset(
    """
    ada adalah agar akan atau bagi bahwa beberapa belum berisi bisa boleh bukan
    cara contoh dalam dan dapat dari demikian dengan di dia digunakan jika juga
    hanya harus hal ini itu kalau karena kata ke ketika kita lain lalu lebih
    membuat melakukan melalui mereka meski menjadi mengapa misalnya oleh pada
    para per perlu saat saja sama sampai sangat satu sebagai sebelum secara
    sedang sehingga sejak semua seperti serta setelah setiap supaya tanpa telah
    tentang tersebut tetapi tidak untuk yang
    user pengguna menyebut menyebutkan menangani berkas file lewat
    pakai dipakai menggunakan gunakan
    """.split()
)

MIN_WORD = 3

# Kemiripan Jaccard = kata kunci bersama / gabungan kata kunci kedua Skill.
# Di bawah 0.35 dinilai cukup berbeda; 0.60 ke atas berarti kata kuncinya nyaris
# sama sehingga lebih baik digabung daripada dibedakan.
SIMILAR_THRESHOLD = 0.35
MERGE_THRESHOLD = 0.60

# Deskripsi di tabel cukup dipotong agar satu baris tetap terbaca.
TRIM_DESCRIPTION = 90
TRIM_KEYWORDS = 8
TRIM_SUGGESTION = 3

WORD_RE = re.compile(r"[a-z0-9]+")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_sibling("validate_skill")


# --------------------------------------------------------------------- membaca


def keywords(text):
    """Kata kunci pembeda: kata isi (>= MIN_WORD) tanpa kata umum deskripsi."""
    return set(
        word
        for word in WORD_RE.findall((text or "").lower())
        if len(word) >= MIN_WORD and word not in STOPWORDS
    )


def read_skills(library):
    """Kembalikan daftar Skill; anak direktori tanpa SKILL.md dilewati."""
    skills = []
    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir) or not os.path.isfile(skill_md):
            continue
        meta = {}
        try:
            with open(skill_md, encoding="utf-8") as fh:
                meta, _, _ = validate_skill.parse_frontmatter(fh.read())
        except OSError as exc:
            print("WARNING tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
        if not meta:
            meta = {}
        name = (meta.get("name") or entry).strip()
        description = " ".join((meta.get("description") or "").split())
        skills.append(
            {
                "dir": entry,
                "name": name,
                "description": description,
                "keywords": keywords(name.replace("-", " ") + " " + description),
            }
        )
    return skills


# --------------------------------------------------------------- pasangan mirip


def distinguishing_sentence(other, unique):
    """Usulan kalimat pembeda untuk satu Skill terhadap pasangannya."""
    if unique:
        return '"Gunakan saat menangani %s."' % ", ".join(unique[:TRIM_SUGGESTION])
    return (
        'sebut pemicu khas yang tidak disebut "%s" (nama berkas, tool, atau gejala)'
        % other["name"]
    )


def similar_pairs(skills):
    """Kembalikan pasangan mirip terurut dari yang paling mirip."""
    pairs = []
    for first in range(len(skills)):
        for second in range(first + 1, len(skills)):
            a, b = skills[first], skills[second]
            shared = a["keywords"] & b["keywords"]
            union = a["keywords"] | b["keywords"]
            if not union:
                continue
            score = len(shared) / float(len(union))
            if score < SIMILAR_THRESHOLD:
                continue
            pairs.append(
                {
                    "a": a,
                    "b": b,
                    "score": score,
                    "shared": sorted(shared),
                    "unique_a": sorted(a["keywords"] - b["keywords"]),
                    "unique_b": sorted(b["keywords"] - a["keywords"]),
                    "label": "GABUNG" if score >= MERGE_THRESHOLD else "SEMPIT",
                }
            )
    pairs.sort(key=lambda pair: (-pair["score"], pair["a"]["name"], pair["b"]["name"]))
    return pairs


# -------------------------------------------------------------------- laporan


def pad(text, width):
    return text + " " * max(0, width - len(text))


def trim(text, limit):
    if len(text) <= limit:
        return text
    if limit <= 3:
        return text[:limit]
    return text[: limit - 3] + "..."


def report_table(skills):
    name_width = max([len("NAMA")] + [len(skill["name"]) for skill in skills])
    print("%s  %s" % (pad("NAMA", name_width), "DESKRIPSI"))
    for skill in sorted(skills, key=lambda item: item["name"]):
        description = skill["description"] or "(deskripsi kosong)"
        print("%s  %s" % (pad(skill["name"], name_width), trim(description, TRIM_DESCRIPTION)))


def report_pair(pair):
    print(
        "- [%s] %s <-> %s (kemiripan %.2f)"
        % (pair["label"], pair["a"]["name"], pair["b"]["name"], pair["score"])
    )
    shared = pair["shared"]
    shown = ", ".join(shared[:TRIM_KEYWORDS])
    if len(shared) > TRIM_KEYWORDS:
        shown += " (+%d)" % (len(shared) - TRIM_KEYWORDS)
    print("  kata kunci sama: %s" % shown)
    print("  usulan pembeda:")
    for skill, other, unique in (
        (pair["a"], pair["b"], pair["unique_a"]),
        (pair["b"], pair["a"], pair["unique_b"]),
    ):
        print("    %s: %s" % (skill["name"], distinguishing_sentence(other, unique)))


def cmd_index(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    skills = read_skills(library)
    print("== Pustaka %s (%d Skill)" % (library, len(skills)))
    if not skills:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0
    print("")
    report_table(skills)

    pairs = similar_pairs(skills)
    merged = [pair for pair in pairs if pair["label"] == "GABUNG"]
    narrowed = [pair for pair in pairs if pair["label"] == "SEMPIT"]

    print("")
    print("== Pasangan mirip (%d)" % len(pairs))
    if not pairs:
        print("   tidak ada")
    for pair in pairs:
        report_pair(pair)

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | pasangan mirip: %d | kandidat gabung: %d | kandidat sempit: %d"
        % (len(skills), len(pairs), len(merged), len(narrowed))
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Indeks Skill dalam satu direktori pustaka dan tandai yang tumpang tindih."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_index(args)


if __name__ == "__main__":
    sys.exit(main())
