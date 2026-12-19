#!/usr/bin/env python3
"""Daftar Skill yang diarsipkan beserta alasan pemindahannya.

Pemakaian:
    python scripts/archive_list.py [dir-arsip] [--file LEDGER]

Direktori arsip default `.learning/archive`. Untuk tiap direktori Skill di arsip
(anak direktori berisi `SKILL.md`), urut nama, skrip menampilkan tanggal dan
alasan pemindahan dari entri ledger terakhir yang `target`-nya sama dengan nama
Skill itu, atau `belum tercatat` bila tidak ada entri yang cocok.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Keluar dengan kode
2 bila direktori arsip tidak ada atau bukan direktori, 0 selain itu. Hanya stdlib;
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


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- membaca


def archived_skills(archive_dir):
    """Kembalikan nama direktori Skill di arsip, urut nama."""
    names = []
    for name in sorted(os.listdir(archive_dir)):
        skill_dir = os.path.join(archive_dir, name)
        if os.path.isdir(skill_dir) and os.path.isfile(
            os.path.join(skill_dir, "SKILL.md")
        ):
            names.append(name)
    return names


def latest_entry(entries, name):
    """Kembalikan (entri ledger terakhir, tanggalnya) untuk target nama Skill."""
    latest = None
    latest_date = None
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        if str(entry.get("target") or "").strip() != name:
            continue
        parsed = ledger.parse_date(entry.get("date"))
        if parsed is None:
            parsed = ledger.parse_date(entry.get("verified"))
        if parsed is None:
            continue
        if latest_date is None or parsed >= latest_date:
            latest = entry
            latest_date = parsed
    return latest, latest_date


def reason_of(entry):
    note = " ".join((entry.get("note") or "").split())
    if note:
        return note
    gap = " ".join((entry.get("gap") or "").split())
    return gap or "(tanpa alasan)"


# -------------------------------------------------------------------- laporan


def cmd_list(args):
    archive_dir = args.archive or os.path.join(
        os.getcwd(), ".learning", "archive"
    )
    if not os.path.exists(archive_dir):
        print(
            "ERROR direktori arsip tidak ada: %s" % archive_dir,
            file=sys.stderr,
        )
        return 2
    if not os.path.isdir(archive_dir):
        print("ERROR bukan direktori: %s" % archive_dir, file=sys.stderr)
        return 2

    names = archived_skills(archive_dir)
    print("== Daftar arsip %s (%d Skill)" % (archive_dir, len(names)))
    if not names:
        print("   tidak ada direktori Skill di arsip ini")
        return 0

    entries = ledger.read_entries(args.file or ledger.default_path())
    recorded = 0
    for name in names:
        entry, checked = latest_entry(entries, name)
        if entry is None:
            print("   %s  belum tercatat" % name)
            continue
        recorded += 1
        print(
            "   %s  %s — %s" % (name, checked.isoformat(), reason_of(entry))
        )

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | tercatat: %d | belum tercatat: %d"
        % (len(names), recorded, len(names) - recorded)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Daftar Skill yang diarsipkan beserta alasan pemindahannya."
    )
    parser.add_argument(
        "archive",
        nargs="?",
        help="direktori arsip Skill (default: .learning/archive)",
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_list(args)


if __name__ == "__main__":
    sys.exit(main())
