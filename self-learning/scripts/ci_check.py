#!/usr/bin/env python3
"""Jalankan semua pemeriksaan pustaka Skill yang hanya membaca dalam satu perintah.

Pemakaian:
    python scripts/ci_check.py <dir-pustaka> [--only <nama>] [--file <berkas.md>]

Pemeriksaan yang dijalankan:
  - validasi ketat tiap Skill lewat `validate_skill.py --strict`
  - check eval lewat `run_evals.py` untuk direktori pustaka
  - pemeriksaan tautan relatif lewat `link_check.py`
  - pemeriksaan blok katalog lewat `catalog_check.py`, hanya bila --file diberi

Dengan --only <nama>, validasi ketat, check eval, dan pemeriksaan tautan hanya
dijalankan untuk Skill itu saja; pemeriksaan katalog tetap berlaku untuk seluruh
pustaka bila --file diberi. Nama Skill yang tidak ada di pustaka menggagalkan
perintah dengan pesan yang jelas.

Setiap pemeriksaan dicetak satu baris `lulus` atau `gagal` beserta nama
pemeriksaannya, lalu satu baris ringkasan jumlah pemeriksaan yang lulus dan
gagal. Tidak ada berkas yang ditulis atau diubah. Keluar dengan kode 1 bila ada
pemeriksaan yang gagal, 0 bila semua lulus, 2 bila masukan tidak sah. Hanya
stdlib; Python 3.8+.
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


library_pack = load_sibling("library_pack")
validate_skill = load_sibling("validate_skill")
run_evals = load_sibling("run_evals")
link_check = load_sibling("link_check")
catalog_check = load_sibling("catalog_check")


# ------------------------------------------------------------------ pemeriksaan


def run_quietly(func, argv):
    """Jalankan skrip saudara tanpa mencetak keluarannya; kembalikan kode keluar."""
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        return func(argv)


def check_validation(skills):
    """Validasi ketat tiap Skill; kembalikan nama Skill yang gagal."""
    failed = []
    for entry, skill_dir in skills:
        if run_quietly(validate_skill.main, [skill_dir, "--strict"]) != 0:
            failed.append(entry)
    return failed


def check_links(skills):
    """Periksa tautan relatif tiap Skill; kembalikan nama Skill yang bermasalah."""
    failed = []
    for entry, skill_dir in skills:
        _scanned, _links, problems = link_check.check_skill(skill_dir)
        if problems:
            failed.append(entry)
    return failed


# -------------------------------------------------------------------- laporan


def cmd_check(args):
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

    entries = library_pack.skill_entries(library)
    if args.only:
        if args.only not in entries:
            print(
                "ERROR Skill tidak ditemukan: %s di %s" % (args.only, library),
                file=sys.stderr,
            )
            return 2
        entries = [args.only]
    print("== Periksa CI %s (%d Skill)" % (library, len(entries)))
    if not entries:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    skills = [(entry, os.path.join(library, entry)) for entry in entries]
    results = []

    failed_validation = check_validation(skills)
    results.append(
        ("validasi ketat", not failed_validation, ", ".join(failed_validation))
    )
    eval_argv = [library]
    if args.only:
        eval_argv += ["--only", args.only]
    results.append((
        "eval",
        run_quietly(run_evals.main, eval_argv) == 0,
        "",
    ))
    failed_links = check_links(skills)
    results.append(("tautan", not failed_links, ", ".join(failed_links)))
    if args.file:
        results.append((
            "katalog %s" % args.file,
            run_quietly(
                catalog_check.main, [library, "--file", args.file]
            ) == 0,
            "",
        ))

    failed = 0
    for label, ok, detail in results:
        line = "   %s: %s" % ("lulus" if ok else "gagal", label)
        if not ok and detail:
            line += " (%s)" % detail
        print(line)
        if not ok:
            failed += 1

    print("== Ringkasan")
    print(
        "   pemeriksaan: %d | lulus: %d | gagal: %d"
        % (len(results), len(results) - failed, failed)
    )
    return 1 if failed else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Jalankan semua pemeriksaan pustaka Skill yang hanya membaca."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--only",
        help="hanya jalankan validasi ketat, eval, dan pemeriksaan tautan untuk Skill ini",
    )
    parser.add_argument(
        "--file",
        help="berkas Markdown tujuan (mis. README.md) untuk pemeriksaan katalog",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_check(args)


if __name__ == "__main__":
    sys.exit(main())
