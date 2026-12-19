#!/usr/bin/env python3
"""Arsipkan satu direktori Skill dari pustaka ke direktori arsip.

Pemakaian:
    python scripts/skill_archive.py <dir-pustaka> <nama-skill> --reason "..." \\
        [--archive <dir-arsip>] [--force] [--yes] [--file LEDGER]

Langkah:
  - direktori Skill <dir-pustaka>/<nama> harus ada dan berisi SKILL.md
  - direktori arsip default `.learning/archive`; direktori Skill di dalamnya
    ditolak bila sudah ada kecuali dengan --force (yang lama ditimpa)
  - sebelum memindahkan, user diminta izin; tanpa --yes, jawaban selain
    y/ya/yes membatalkan tanpa mengubah apa pun
  - direktori Skill dipindahkan ke <dir-arsip>/<nama>, lalu alasan pemindahan
    dicatat sebagai entri baru di ledger

Berkas Skill lain di pustaka tidak disentuh. Keluar dengan kode 2 bila masukan
tidak sah, 1 bila pemindahan atau ledger gagal, 0 selain itu. Hanya stdlib;
Python 3.8+.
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


def ledger_entry(name, reason, library, archive_path, date):
    return {
        "v": 1,
        "date": date,
        "gap": "arsip Skill %s: %s" % (name, reason),
        "decision": "none",
        "target": name,
        "sources": [
            "skill_archive.py: %s -> %s"
            % (os.path.join(library, name), archive_path)
        ],
        "confidence": "A",
        "note": reason,
        "verified": date,
    }


# -------------------------------------------------------------------- perintah


def ask_permission(name, library, archive_dir):
    """Tanyakan izin ke user; kembalikan True bila diizinkan."""
    print(
        "Pindahkan Skill '%s' dari %s ke %s? [y/N]"
        % (name, library, archive_dir)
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


def cmd_archive(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    name = args.name
    skill_dir = os.path.join(library, name)
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if (
        os.path.basename(name) != name
        or name in (".", "..")
        or not os.path.isdir(skill_dir)
        or not os.path.isfile(skill_md)
    ):
        print(
            "ERROR Skill tidak ditemukan: %s di %s" % (name, library),
            file=sys.stderr,
        )
        return 2

    archive_dir = args.archive or os.path.join(
        os.getcwd(), ".learning", "archive"
    )
    if os.path.exists(archive_dir) and not os.path.isdir(archive_dir):
        print(
            "ERROR arsip bukan direktori: %s" % archive_dir, file=sys.stderr
        )
        return 2
    target = os.path.join(archive_dir, name)
    if os.path.exists(target) and not args.force:
        print(
            "ERROR sudah ada di arsip: %s. Pakai --force untuk menimpanya."
            % target,
            file=sys.stderr,
        )
        return 2

    if not args.yes and not ask_permission(name, library, archive_dir):
        print("Dibatalkan: tidak ada yang dipindahkan.")
        return 0

    try:
        os.makedirs(archive_dir, exist_ok=True)
        if os.path.exists(target):
            remove_existing(target)
        shutil.move(skill_dir, target)
    except OSError as exc:
        print(
            "ERROR gagal memindahkan %s: %s" % (skill_dir, exc),
            file=sys.stderr,
        )
        return 1

    ledger_path = args.file or ledger.default_path()
    entries = ledger.read_entries(ledger_path)
    entry = ledger_entry(name, args.reason, library, target, ledger.today())
    entry["id"] = ledger.next_id(entries)
    if not ledger.append_entry(ledger_path, entry):
        return 1

    print("== Arsipkan Skill %s" % name)
    print("   dari: %s" % os.path.join(library, name))
    print("   ke: %s" % target)
    print("   alasan: %s" % args.reason)
    print("   ledger: %s (entri %d)" % (ledger_path, entry["id"]))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Pindahkan satu direktori Skill dari pustaka ke direktori arsip."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("name", help="nama direktori Skill yang diarsipkan")
    parser.add_argument(
        "--reason", required=True, help="alasan pemindahan, dicatat di ledger"
    )
    parser.add_argument(
        "--archive",
        help="direktori arsip (default: .learning/archive di direktori kerja)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa direktori Skill yang sudah ada di arsip",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="jangan bertanya; langsung pindahkan",
    )
    parser.add_argument("--file", help="lokasi ledger (default: .learning/ledger.jsonl)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_archive(args)


if __name__ == "__main__":
    sys.exit(main())
