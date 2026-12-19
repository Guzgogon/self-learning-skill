#!/usr/bin/env python3
"""Perbarui blok katalog di sebuah berkas bila katalognya sudah tidak mutakhir.

Pemakaian:
    python scripts/catalog_update.py <dir-pustaka> --file <berkas.md> [--check]

Pemeriksaannya memakai aturan `catalog_check.py`: blok di antara penanda
(`<!-- katalog:mulai -->` dan `<!-- katalog:selesai -->`, aturan sama dengan
`catalog_insert.py`) dibandingkan per Skill dengan katalog yang dihasilkan dari
direktori pustaka saat ini. Blok ditulis ulang dengan katalog terbaru lewat
penyisip katalog hanya bila ada Skill hilang, kelebihan, atau baris berbeda.
Tanpa perubahan, berkas tidak disentuh. Penanda yang tidak ada, ganda, atau
terbalik menggagalkan perintah dengan pesan yang jelas. Bagian berkas di luar
penanda dan berkas Skill asal tidak diubah.

Dengan --check, rencana perubahan hanya dilaporkan dan tidak ada berkas yang
ditulis. Keluar dengan kode 1 bila katalog tidak mutakhir (dengan --check) atau
bila berkas gagal ditulis, 0 selain itu, 2 bila masukan tidak sah. Hanya stdlib;
Python 3.8+.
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


library_catalog = load_sibling("library_catalog")
catalog_insert = load_sibling("catalog_insert")
catalog_check = load_sibling("catalog_check")


# -------------------------------------------------------------------- perintah


def cmd_update(args):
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
    start, end, problem = catalog_insert.find_markers(lines)
    if problem:
        print("ERROR penanda tidak sah di %s: %s" % (target, problem), file=sys.stderr)
        return 2

    rows = library_catalog.catalog_rows(library)
    catalog = library_catalog.render_catalog(rows)
    expected, expected_order = catalog_check.parse_rows(catalog.split("\n"))
    actual, actual_order = catalog_check.parse_rows(lines[start + 1:end])

    missing = [name for name in expected_order if name not in actual]
    extra = [name for name in actual_order if name not in expected]
    changed = [
        name for name in expected_order
        if name in actual and actual[name] != expected[name]
    ]

    print("== Perbarui katalog %s" % target)
    print("   pustaka: %s (%d Skill)" % (library, len(expected)))
    if not (missing or extra or changed):
        print("   katalog sudah mutakhir; berkas tidak disentuh")
        return 0

    print(
        "   hilang: %d | kelebihan: %d | berbeda: %d"
        % (len(missing), len(extra), len(changed))
    )
    if args.check:
        print("   akan ditulis: %s" % target)
        print("   --check: tidak ada berkas yang ditulis")
        return 1

    updated = "\n".join(
        lines[:start + 1] + catalog.split("\n") + lines[end:]
    )
    try:
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(updated)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (target, exc), file=sys.stderr)
        return 1

    print("   ditulis: %s" % target)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Perbarui blok katalog pustaka di sebuah berkas bila tidak mutakhir."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--file",
        required=True,
        help="berkas Markdown tujuan (mis. README.md) yang memuat penanda katalog",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana perubahan, tanpa menulis berkas",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_update(args)


if __name__ == "__main__":
    sys.exit(main())
