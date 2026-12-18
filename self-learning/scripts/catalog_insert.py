#!/usr/bin/env python3
"""Sisipkan katalog Markdown pustaka Skill ke sebuah berkas di antara penanda.

Pemakaian:
    python scripts/catalog_insert.py <dir-pustaka> --file <berkas.md>

Katalog ditulis persis seperti `library_catalog.py` (tabel Nama, Deskripsi, Status,
Klaim Sumber) dan diletakkan di antara dua baris penanda di berkas tujuan:

    <!-- katalog:mulai -->
    <!-- katalog:selesai -->

Blok lama di antara penanda diganti; bagian berkas di luar penanda tidak
disentuh. Bila katalog baru sama persis dengan blok lama, berkas tidak ditulis.
Penanda yang tidak ada, ganda, atau terbalik menggagalkan perintah dengan pesan
yang jelas tanpa mengubah berkas. Berkas Skill asal hanya dibaca; hanya berkas
tujuan yang ditulis. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

START_MARKER = "<!-- katalog:mulai -->"
END_MARKER = "<!-- katalog:selesai -->"


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library_catalog = load_sibling("library_catalog")


# --------------------------------------------------------------------- penanda


def find_markers(lines):
    """Kembalikan (indeks mulai, indeks selesai, masalah) untuk baris penanda."""
    starts = [i for i, line in enumerate(lines) if line.strip() == START_MARKER]
    ends = [i for i, line in enumerate(lines) if line.strip() == END_MARKER]
    if not starts:
        return None, None, "penanda mulai tidak ditemukan: %s" % START_MARKER
    if not ends:
        return None, None, "penanda selesai tidak ditemukan: %s" % END_MARKER
    if len(starts) > 1:
        return None, None, "penanda mulai lebih dari satu: %s" % START_MARKER
    if len(ends) > 1:
        return None, None, "penanda selesai lebih dari satu: %s" % END_MARKER
    if ends[0] < starts[0]:
        return None, None, "penanda selesai muncul sebelum penanda mulai"
    return starts[0], ends[0], None


# -------------------------------------------------------------------- perintah


def cmd_insert(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    target = args.file
    if os.path.isdir(target):
        print("ERROR berkas tidak boleh berupa direktori: %s" % target, file=sys.stderr)
        return 2
    if not os.path.isfile(target):
        print("ERROR berkas tidak ditemukan: %s" % target, file=sys.stderr)
        return 2

    try:
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR gagal membaca %s: %s" % (target, exc), file=sys.stderr)
        return 2

    lines = text.split("\n")
    start, end, problem = find_markers(lines)
    if problem:
        print("ERROR penanda tidak sah di %s: %s" % (target, problem), file=sys.stderr)
        return 2

    rows = library_catalog.catalog_rows(library)
    catalog = library_catalog.render_catalog(rows)
    catalog_lines = catalog.split("\n")

    old_block = "\n".join(lines[start + 1:end])
    new_block = "\n".join(catalog_lines)
    if old_block == new_block:
        print("Katalog sudah sama: %s; berkas tidak diubah" % target)
        return 0

    updated = "\n".join(lines[:start + 1] + catalog_lines + lines[end:])
    try:
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(updated)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (target, exc), file=sys.stderr)
        return 1

    action = "diganti" if old_block.strip() else "disisipkan"
    print("Katalog %s: %s (%d Skill)" % (action, target, len(rows)))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Sisipkan katalog Markdown pustaka di antara penanda pada sebuah berkas."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--file",
        required=True,
        help="berkas Markdown tujuan (mis. README.md) yang memuat penanda katalog",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_insert(args)


if __name__ == "__main__":
    sys.exit(main())
