#!/usr/bin/env python3
"""Cari Skill yang cocok untuk satu pertanyaan atau query.

Pemakaian:
    python scripts/skill_find.py <dir-pustaka> "<query>" [--limit 5]

Skrip menilai semua Skill di direktori pustaka memakai kata kunci yang sama
dengan `skill_index.py` dan `selection_eval.py` (kata isi nama + deskripsi tanpa
kata umum), lalu menampilkan beberapa Skill dengan skor Jaccard tertinggi:

    skor = kata kunci bersama (query dan Skill) / kata kunci gabungan

Hanya Skill dengan skor di atas nol yang ditampilkan, lengkap dengan nama, skor,
dan lokasi berkas SKILL.md-nya. Semua langkah hanya membaca berkas; tidak ada
yang ditulis. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


skill_index = load_sibling("skill_index")
selection_eval = load_sibling("selection_eval")


def skill_paths(library, skills):
    """Petakan nama Skill ke lokasi berkas SKILL.md-nya."""
    paths = {}
    for skill in skills:
        paths.setdefault(
            skill["name"], os.path.join(library, skill["dir"], "SKILL.md")
        )
    return paths


def cmd_find(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    query = " ".join((args.query or "").split())
    if not query:
        print("ERROR query kosong", file=sys.stderr)
        return 2
    if args.limit < 1:
        print("ERROR --limit minimal 1", file=sys.stderr)
        return 2

    skills = skill_index.read_skills(library)
    print("== Pustaka %s (%d Skill)" % (library, len(skills)))
    if not skills:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    paths = skill_paths(library, skills)
    matches = [
        (value, name) for value, name in selection_eval.rank(query, skills) if value > 0
    ]
    shown = matches[: args.limit]
    print("   query: %s" % query)
    print("")
    if not shown:
        print("   tidak ada Skill yang cocok dengan kata kunci query")
        print("")
        print("== Ringkasan")
        print("   Skill: %d | cocok: 0 | ditampilkan: 0" % len(skills))
        return 0

    for position, (value, name) in enumerate(shown, 1):
        print("   %d. [%.2f] %s" % (position, value, name))
        print("      lokasi: %s" % paths.get(name, "-"))

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | cocok: %d | ditampilkan: %d"
        % (len(skills), len(matches), len(shown))
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Cari Skill yang cocok untuk satu query memakai kata kunci skill_index."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("query", help="pertanyaan atau permintaan yang dicari Skill-nya")
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="jumlah Skill teratas yang ditampilkan (default: 5)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_find(args)


if __name__ == "__main__":
    sys.exit(main())
