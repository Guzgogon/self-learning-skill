#!/usr/bin/env python3
"""Pulihkan satu direktori Skill dari direktori arsip ke pustaka.

Pemakaian:
    python scripts/skill_restore.py <dir-pustaka> <nama-skill> \\
        [--archive <dir-arsip>] [--force] [--yes] [--file LEDGER]

Langkah:
  - direktori arsip default `.learning/archive`; direktori Skill <dir-arsip>/<nama>
    harus ada dan berisi SKILL.md
  - direktori Skill di pustaka ditolak bila sudah ada kecuali dengan --force
    (yang lama ditimpa)
  - sebelum memindahkan, user diminta izin; tanpa --yes, jawaban selain
    y/ya/yes membatalkan tanpa mengubah apa pun
  - direktori Skill dipindahkan ke <dir-pustaka>/<nama>, lalu pemulihan dicatat
    sebagai entri baru di ledger

Berkas Skill lain di pustaka dan di arsip tidak disentuh. Keluar dengan kode 2
bila masukan tidak sah, 1 bila pemindahan atau ledger gagal, 0 selain itu.
Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import shutil
import sys

YES_ANSWERS = ("y", "ya", "yes")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# ---------------------------------------------------------------------- ledger


def ledger_entry(name, library, archive_path, date):
    return {
        "v": 1,
        "date": date,
        "gap": "pulihkan Skill %s dari arsip" % name,
        "decision": "none",
        "target": name,
        "sources": [
            "skill_restore.py: %s -> %s"
            % (archive_path, os.path.join(library, name))
        ],
        "confidence": "A",
        "note": "dipulihkan dari arsip",
        "verified": date,
    }


# -------------------------------------------------------------------- perintah


def ask_permission(name, archive_path, library):
    """Tanyakan izin ke user; kembalikan True bila diizinkan."""
    print(
        "Pulihkan Skill '%s' dari %s ke %s? [y/N]"
        % (name, archive_path, library)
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


def cmd_restore(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    archive_dir = args.archive or os.path.join(
        os.getcwd(), ".learning", "archive"
    )
    if not os.path.isdir(archive_dir):
        print(
            "ERROR direktori arsip tidak ada: %s" % archive_dir,
            file=sys.stderr,
        )
        return 2

    name = args.name
    archive_path = os.path.join(archive_dir, name)
    skill_md = os.path.join(archive_path, "SKILL.md")
    if (
        os.path.basename(name) != name
        or name in (".", "..")
        or not os.path.isdir(archive_path)
        or not os.path.isfile(skill_md)
    ):
        print(
            "ERROR Skill tidak ditemukan di arsip: %s di %s"
            % (name, archive_dir),
            file=sys.stderr,
        )
        return 2

    target = os.path.join(library, name)
    if os.path.exists(target) and not args.force:
        print(
            "ERROR sudah ada di pustaka: %s. Pakai --force untuk menimpanya."
            % target,
            file=sys.stderr,
        )
        return 2

    if not args.yes and not ask_permission(name, archive_path, library):
        print("Dibatalkan: tidak ada yang dipindahkan.")
        return 0

    try:
        if os.path.exists(target):
            remove_existing(target)
        shutil.move(archive_path, target)
    except OSError as exc:
        print(
            "ERROR gagal memindahkan %s: %s" % (archive_path, exc),
            file=sys.stderr,
        )
        return 1

    ledger_path = args.file or ledger.default_path()
    entries = ledger.read_entries(ledger_path)
    entry = ledger_entry(name, library, archive_path, ledger.today())
    entry["id"] = ledger.next_id(entries)
    if not ledger.append_entry(ledger_path, entry):
        return 1

    print("== Pulihkan Skill %s" % name)
    print("   dari: %s" % archive_path)
    print("   ke: %s" % target)
    print("   ledger: %s (entri %d)" % (ledger_path, entry["id"]))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Pindahkan satu direktori Skill dari arsip kembali ke pustaka."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("name", help="nama direktori Skill yang dipulihkan")
    parser.add_argument(
        "--archive",
        help="direktori arsip (default: .learning/archive di direktori kerja)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa direktori Skill yang sudah ada di pustaka",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="jangan bertanya; langsung pulihkan",
    )
    parser.add_argument("--file", help="lokasi ledger (default: .learning/ledger.jsonl)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_restore(args)


if __name__ == "__main__":
    sys.exit(main())
