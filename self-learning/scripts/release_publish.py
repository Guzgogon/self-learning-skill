#!/usr/bin/env python3
"""Potong satu rilis lalu perbarui blok katalog di berkas tujuan.

Pemakaian:
    python scripts/release_publish.py <dir-pustaka> --out-dir <dir-rilis> \\
        [--file <berkas.md>] [--force]

Langkah:
  1. `potong rilis` — memotong rilis dengan aturan `release_cut.py`: arsip
     bertanggal `release-<tanggal>.zip` dan catatan rilisnya
  2. `perbarui katalog <berkas>` — hanya bila --file diberi: memperbarui blok
     katalog di berkas tujuan dengan aturan `catalog_update.py`

Sebelum satu langkah pun dijalankan, masukan diperiksa: direktori pustaka harus
ada, berkas tujuan (bila diberi) harus ada dan penandanya sah, dan arsip rilis
hari ini ditolak bila sudah ada kecuali dengan --force. Kegagalan masukan itu
dipastikan sebelum arsip ditulis. Berkas Skill asal tidak diubah.

Setiap langkah dicetak satu baris `lulus` atau `gagal` beserta nama langkahnya,
lalu satu baris ringkasan jumlah langkah yang lulus dan gagal. Keluar dengan kode
2 bila masukan tidak sah, 1 bila ada langkah yang gagal, 0 bila semua lulus.
Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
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


release_cut = load_sibling("release_cut")
catalog_update = load_sibling("catalog_update")
catalog_insert = load_sibling("catalog_insert")


def run_quietly(func, argv):
    """Jalankan skrip saudara tanpa mencetak keluarannya; kembalikan kode keluar."""
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        return func(argv)


# -------------------------------------------------------------------- laporan


def cmd_publish(args):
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

    date_text = dt.date.today().isoformat()
    archive_out = os.path.join(args.out_dir, "release-%s.zip" % date_text)
    if os.path.exists(archive_out) and not args.force:
        print(
            "ERROR arsip rilis sudah ada: %s. Pakai --force untuk menimpanya."
            % archive_out,
            file=sys.stderr,
        )
        return 2

    print("== Potong rilis %s (%s)" % (library, date_text))
    steps = []

    cut_argv = [library, "--out-dir", args.out_dir]
    if args.force:
        cut_argv.append("--force")
    cut_ok = run_quietly(release_cut.main, cut_argv) == 0
    steps.append(("potong rilis", cut_ok))

    if cut_ok and args.file:
        steps.append((
            "perbarui katalog %s" % args.file,
            run_quietly(
                catalog_update.main, [library, "--file", args.file]
            ) == 0,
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
        description="Potong satu rilis lalu perbarui blok katalog di berkas tujuan."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--out-dir",
        required=True,
        help="direktori untuk release-<tanggal>.zip dan catatan rilisnya",
    )
    parser.add_argument(
        "--file",
        help="berkas Markdown tujuan (mis. README.md) untuk memperbarui katalog",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa arsip rilis hari ini yang sudah ada",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_publish(args)


if __name__ == "__main__":
    sys.exit(main())
