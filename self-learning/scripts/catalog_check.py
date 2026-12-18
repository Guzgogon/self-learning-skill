#!/usr/bin/env python3
"""Periksa apakah blok katalog di sebuah berkas sudah mutakhir.

Pemakaian:
    python scripts/catalog_check.py <dir-pustaka> --file <berkas.md>

Blok katalog di antara penanda (`<!-- katalog:mulai -->` dan
`<!-- katalog:selesai -->`, aturan sama dengan `catalog_insert.py`) dibandingkan
per Skill dengan katalog yang dihasilkan dari direktori pustaka saat ini lewat
`library_catalog.py`:
  - Skill yang ada di katalog pustaka tetapi tidak ada di blok -> hilang
  - Skill yang ada di blok tetapi tidak ada di pustaka -> kelebihan
  - Skill yang ada di keduanya tetapi barisnya berbeda -> berbeda

Penanda yang tidak ada, ganda, atau terbalik menggagalkan perintah dengan pesan
yang jelas. Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah.
Keluar dengan kode 1 bila katalog tidak mutakhir, 0 bila mutakhir, 2 bila
masukan tidak sah. Hanya stdlib; Python 3.8+.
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


# ---------------------------------------------------------------------- baris


def split_cells(line):
    """Pisahkan baris tabel Markdown jadi sel; pipa ter-escape tidak memisah."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells = []
    current = ""
    escaped = False
    for char in text:
        if escaped:
            current += char
            escaped = False
        elif char == "\\":
            current += char
            escaped = True
        elif char == "|":
            cells.append(current.strip())
            current = ""
        else:
            current += char
    cells.append(current.strip())
    return cells


def parse_rows(lines):
    """Petakan nama Skill ke baris tabelnya, urut kemunculan pertama."""
    rows = {}
    order = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = split_cells(stripped)
        if not cells or all(set(cell) <= set("-: ") for cell in cells):
            continue
        name = cells[0]
        if name.lower() == "nama" or name in rows:
            continue
        rows[name] = line
        order.append(name)
    return rows, order


# -------------------------------------------------------------------- laporan


def cmd_check(args):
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
    expected, expected_order = parse_rows(catalog.split("\n"))
    actual, actual_order = parse_rows(lines[start + 1:end])

    missing = [name for name in expected_order if name not in actual]
    extra = [name for name in actual_order if name not in expected]
    changed = [
        name for name in expected_order
        if name in actual and actual[name] != expected[name]
    ]

    print("== Periksa katalog %s" % target)
    print("   pustaka: %s (%d Skill)" % (library, len(expected)))
    if not (missing or extra or changed):
        print("   katalog sudah mutakhir")
    if missing:
        print("   hilang: %d" % len(missing))
        for name in missing:
            print("      - %s" % name)
    if extra:
        print("   kelebihan: %d" % len(extra))
        for name in extra:
            print("      - %s" % name)
    if changed:
        print("   berbeda: %d" % len(changed))
        for name in changed:
            print("      - %s" % name)
            print("         katalog: %s" % actual[name].strip())
            print("         pustaka: %s" % expected[name].strip())
    print(
        "   Skill: %d | hilang: %d | kelebihan: %d | berbeda: %d"
        % (len(expected), len(missing), len(extra), len(changed))
    )
    return 1 if (missing or extra or changed) else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Periksa apakah blok katalog pustaka di sebuah berkas sudah mutakhir."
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
    return cmd_check(args)


if __name__ == "__main__":
    sys.exit(main())
