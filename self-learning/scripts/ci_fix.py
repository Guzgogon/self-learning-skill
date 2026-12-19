#!/usr/bin/env python3
"""Jalankan perbaikan yang bisa dilakukan setelah pemeriksaan pustaka Skill.

Pemakaian:
    python scripts/ci_fix.py <dir-pustaka> [--file <berkas.md>] [--check]

Langkah perbaikan:
  1. `ganti tautan` — mengganti tautan relatif rusak dengan usulan terdekat
     lewat aturan `link_fix.py`
  2. `perbarui katalog <berkas>` — hanya bila --file diberi: memperbarui blok
     katalog di berkas tujuan lewat aturan `catalog_update.py`

Direktori pustaka yang tidak ada atau bukan direktori, berkas tujuan yang tidak
sah, dan penanda katalog yang tidak sah gagal dengan pesan yang jelas sebelum
satu langkah pun dijalankan.

Dengan --check, tiap langkah dijalankan dalam mode rencana sehingga tidak ada
berkas yang ditulis. Setiap langkah dicetak satu baris `lulus` atau `gagal`
beserta nama langkahnya, lalu satu baris ringkasan jumlah langkah yang lulus dan
gagal. Keluar dengan kode 2 bila masukan tidak sah, 1 bila ada langkah yang
gagal, 0 selain itu. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import io
import os
import sys
from contextlib import redirect_stderr, redirect_stdout


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


link_fix = load_sibling("link_fix")
catalog_update = load_sibling("catalog_update")
catalog_insert = load_sibling("catalog_insert")


def run_step(func, argv):
    """Jalankan satu langkah tanpa mencetak keluarannya; kembalikan lulus atau tidak."""
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = func(argv)
    failed = any(
        line.strip().startswith("ERROR ") for line in err.getvalue().splitlines()
    )
    return code in (0, 1) and not failed


# -------------------------------------------------------------------- laporan


def cmd_fix(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    if args.file:
        if os.path.isdir(args.file):
            print(
                "ERROR berkas tidak boleh berupa direktori: %s" % args.file,
                file=sys.stderr,
            )
            return 2
        if not os.path.isfile(args.file):
            print("ERROR berkas tidak ditemukan: %s" % args.file, file=sys.stderr)
            return 2
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print(
                "ERROR gagal membaca %s: %s" % (args.file, exc),
                file=sys.stderr,
            )
            return 2
        _start, _end, problem = catalog_insert.find_markers(text.split("\n"))
        if problem:
            print(
                "ERROR penanda tidak sah di %s: %s" % (args.file, problem),
                file=sys.stderr,
            )
            return 2

    print("== Perbaiki %s" % library)
    steps = []

    link_argv = [library]
    if args.check:
        link_argv.append("--check")
    steps.append(("ganti tautan", run_step(link_fix.main, link_argv)))

    if args.file:
        catalog_argv = [library, "--file", args.file]
        if args.check:
            catalog_argv.append("--check")
        steps.append((
            "perbarui katalog %s" % args.file,
            run_step(catalog_update.main, catalog_argv),
        ))

    failed = 0
    for label, ok in steps:
        print("   %s: %s" % ("lulus" if ok else "gagal", label))
        if not ok:
            failed += 1

    print("== Ringkasan")
    print(
        "   langkah: %d | lulus: %d | gagal: %d"
        % (len(steps), len(steps) - failed, failed)
    )
    return 1 if failed else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Perbaiki tautan relatif Skill lalu perbarui blok katalog."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--file",
        help="berkas Markdown tujuan (mis. README.md) untuk memperbarui katalog",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana perbaikan, tanpa menulis berkas",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_fix(args)


if __name__ == "__main__":
    sys.exit(main())
