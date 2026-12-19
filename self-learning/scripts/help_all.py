#!/usr/bin/env python3
"""Daftar semua skrip `.py` di satu direktori scripts dan kegunaannya.

Pemakaian:
    python scripts/help_all.py [dir-scripts]

Tanpa argumen, direktori `scripts/` tempat skrip ini berada yang dipakai. Untuk
tiap berkas `.py` di direktori itu, urut nama berkas, skrip membaca deskripsi
docstring pertamanya tanpa menjalankan berkasnya, lalu mencetak satu baris:

    <nama-berkas>  <ringkasan satu baris>

Bila tidak ada docstring atau baris pertamanya kosong, baris itu ditulis
`(tanpa deskripsi)`. Berkas selain `.py` dan subdirektori dilewati.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Keluar dengan kode
2 bila direktori scripts tidak ada atau bukan direktori, 0 selain itu. Hanya
stdlib; Python 3.8+.
"""

import argparse
import ast
import os
import sys


# -------------------------------------------------------------------- membaca


def description_of(path):
    """Kembalikan baris pertama docstring modul, atau string kosong bila tidak ada."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return ""
    try:
        docstring = ast.get_docstring(ast.parse(text))
    except SyntaxError:
        return ""
    for line in (docstring or "").splitlines():
        cleaned = " ".join(line.split())
        if cleaned:
            return cleaned
    return ""


def script_entries(directory):
    return [
        name for name in sorted(os.listdir(directory))
        if name.endswith(".py") and os.path.isfile(os.path.join(directory, name))
    ]


# -------------------------------------------------------------------- laporan


def cmd_list(args):
    directory = args.directory or os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(directory):
        print("ERROR direktori scripts tidak ada: %s" % directory, file=sys.stderr)
        return 2
    if not os.path.isdir(directory):
        print("ERROR bukan direktori: %s" % directory, file=sys.stderr)
        return 2

    names = script_entries(directory)
    print("== Skrip %s (%d skrip)" % (directory, len(names)))
    if not names:
        print("   tidak ada skrip .py di sini")
        return 0

    width = max(len(name) for name in names)
    with_description = 0
    for name in names:
        summary = description_of(os.path.join(directory, name))
        if summary:
            with_description += 1
        else:
            summary = "(tanpa deskripsi)"
        print("   %s  %s" % (name.ljust(width), summary))

    print("")
    print("== Ringkasan")
    print(
        "   skrip: %d | berdeskripsi: %d | tanpa deskripsi: %d"
        % (len(names), with_description, len(names) - with_description)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Daftar semua skrip .py di satu direktori scripts beserta kegunaannya."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        help="direktori scripts (default: direktori skrip ini)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_list(args)


if __name__ == "__main__":
    sys.exit(main())
