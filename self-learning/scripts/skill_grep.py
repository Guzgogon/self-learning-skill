#!/usr/bin/env python3
"""Cari satu kata atau pola regex di berkas semua Skill dalam satu pustaka.

Pemakaian:
    python scripts/skill_grep.py <dir-pustaka> <pola>

Yang diperiksa untuk setiap Skill hanyalah `SKILL.md`, semua berkas di
`reference/`, dan semua berkas di `evals/` — sama dengan isi arsip
`library_pack.py`. Tiap baris yang cocok dilaporkan seperti grep:

    <nama-skill>/<path-relatif>:<nomor-baris>: <isi baris>

Pola dibaca sebagai regex Python (tanpa peka baris baru). Skrip hanya membaca:
tidak ada berkas yang ditulis atau diubah. Keluar dengan kode 0 bila ada yang
cocok, 1 bila tidak ada, 2 bila masukan tidak sah. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library_pack = load_sibling("library_pack")


# ---------------------------------------------------------------------- cari


def grep_library(library, regex):
    """Kembalikan daftar (skill, path relatif, nomor baris, isi) yang cocok."""
    matches = []
    for entry in library_pack.skill_entries(library):
        skill_dir = os.path.join(library, entry)
        for full, rel in library_pack.collect_files(skill_dir):
            try:
                with open(full, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError as exc:
                print(
                    "WARNING tidak bisa membaca %s: %s" % (full, exc),
                    file=sys.stderr,
                )
                continue
            for number, line in enumerate(text.splitlines(), 1):
                if regex.search(line):
                    matches.append((entry, rel, number, line))
    return matches


# -------------------------------------------------------------------- laporan


def cmd_grep(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    try:
        regex = re.compile(args.pattern)
    except re.error as exc:
        print(
            "ERROR pola tidak sah: %s (%s)" % (args.pattern, exc),
            file=sys.stderr,
        )
        return 2

    entries = library_pack.skill_entries(library)
    print(
        '== Cari pola "%s" di %s (%d Skill)' % (args.pattern, library, len(entries))
    )

    matches = grep_library(library, regex)
    skills_hit = set()
    files_hit = set()
    for entry, rel, number, line in matches:
        skills_hit.add(entry)
        files_hit.add((entry, rel))
        print("%s/%s:%d: %s" % (entry, rel, number, line))

    if not matches:
        print("   tidak ada yang cocok")
    print(
        "   cocok: %d | berkas: %d | Skill: %d"
        % (len(matches), len(files_hit), len(skills_hit))
    )
    return 0 if matches else 1


def build_parser():
    parser = argparse.ArgumentParser(
        description="Cari kata atau pola regex di berkas semua Skill dalam satu pustaka."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "pattern",
        help="kata atau pola regex yang dicari, mis. 'kuirk' atau 'status:\\s*\\w+'",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_grep(args)


if __name__ == "__main__":
    sys.exit(main())
