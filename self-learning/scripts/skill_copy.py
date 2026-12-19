#!/usr/bin/env python3
"""Salin satu direktori Skill dari satu pustaka ke pustaka lain.

Pemakaian:
    python scripts/skill_copy.py <pustaka-asal> <pustaka-tujuan> <nama> \\
        [--force] [--yes]

Langkah:
  - kedua pustaka harus ada dan berupa direktori
  - direktori Skill <pustaka-asal>/<nama> harus ada dan berisi `SKILL.md`
  - direktori Skill di pustaka tujuan ditolak bila sudah ada kecuali dengan
    --force (yang lama diganti seluruhnya)
  - sebelum menyalin, user diminta izin; tanpa --yes, jawaban selain y/ya/yes
    membatalkan tanpa mengubah apa pun
  - seluruh direktori Skill disalin ke <pustaka-tujuan>/<nama>

Skill lain di kedua pustaka dan berkas di pustaka asal tidak diubah. Keluar
dengan kode 2 bila masukan tidak sah, 1 bila penyalinan gagal, 0 selain itu.
Hanya stdlib; Python 3.8+.
"""

import argparse
import os
import shutil
import sys

YES_ANSWERS = ("y", "ya", "yes")


# -------------------------------------------------------------------- perintah


def ask_permission(name, source, destination):
    """Tanyakan izin ke user; kembalikan True bila diizinkan."""
    print(
        "Salin Skill '%s' dari %s ke %s? [y/N]"
        % (name, source, destination)
    )
    sys.stdout.flush()
    try:
        answer = sys.stdin.readline()
    except (OSError, ValueError):
        answer = ""
    return answer.strip().lower() in YES_ANSWERS


def remove_existing(target):
    if os.path.isdir(target) and not os.path.islink(target):
        shutil.rmtree(target)
    else:
        os.remove(target)


def cmd_copy(args):
    source = args.source
    destination = args.destination
    if not os.path.isdir(source):
        print(
            "ERROR pustaka asal bukan direktori: %s" % source,
            file=sys.stderr,
        )
        return 2
    if not os.path.isdir(destination):
        print(
            "ERROR pustaka tujuan bukan direktori: %s" % destination,
            file=sys.stderr,
        )
        return 2

    name = args.name
    source_dir = os.path.join(source, name)
    skill_md = os.path.join(source_dir, "SKILL.md")
    if (
        os.path.basename(name) != name
        or name in (".", "..")
        or not os.path.isdir(source_dir)
        or not os.path.isfile(skill_md)
    ):
        print(
            "ERROR Skill tidak ditemukan di pustaka asal: %s di %s"
            % (name, source),
            file=sys.stderr,
        )
        return 2

    target = os.path.join(destination, name)
    if os.path.exists(target) and not args.force:
        print(
            "ERROR sudah ada di pustaka tujuan: %s. Pakai --force untuk menimpanya."
            % target,
            file=sys.stderr,
        )
        return 2

    if not args.yes and not ask_permission(name, source, destination):
        print("Dibatalkan: tidak ada yang disalin.")
        return 0

    try:
        if os.path.exists(target):
            remove_existing(target)
        shutil.copytree(source_dir, target)
    except OSError as exc:
        print(
            "ERROR gagal menyalin %s: %s" % (source_dir, exc),
            file=sys.stderr,
        )
        return 1

    print("== Salin Skill %s" % name)
    print("   dari: %s" % source_dir)
    print("   ke: %s" % target)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Salin satu direktori Skill ke direktori pustaka lain."
    )
    parser.add_argument("source", help="pustaka asal yang berisi <nama>/SKILL.md")
    parser.add_argument("destination", help="pustaka tujuan untuk salinan Skill")
    parser.add_argument("name", help="nama direktori Skill yang disalin")
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa direktori Skill yang sudah ada di pustaka tujuan",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="jangan bertanya; langsung salin",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_copy(args)


if __name__ == "__main__":
    sys.exit(main())
