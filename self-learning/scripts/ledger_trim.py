#!/usr/bin/env python3
"""Pindahkan catatan ledger lama ke berkas arsip.

Pemakaian:
    python scripts/ledger_trim.py --before YYYY-MM-DD [--file LEDGER]
        [--out-dir DIR] [--force] [--check]

Skrip memindahkan catatan ledger yang tanggalnya sah dan sebelum tanggal
`--before` ke `ledger-<tanggal>.jsonl` di direktori arsip (default
`.learning/archive`; atau `--out-dir`), lalu menulis ulang ledger tanpa
catatan itu; catatan lain tetap dengan urutan semula. Catatan tanpa tanggal
atau bertanggal tidak sah dibiarkan di ledger.

Arsip yang sudah ada ditolak kecuali dengan `--force`. Dengan `--check`, hanya
rencana yang dilaporkan dan tidak ada berkas yang ditulis. Direktori arsip
harus sudah ada. Ledger asal hanya dibaca untuk menentukan catatan; berkas yang
ditulis adalah arsip dan ledger yang sama setelah catatan lama dipindahkan.

Kode keluar 2 bila tanggal --before tidak sah, ledger tidak ada, direktori arsip
tidak ada atau bukan direktori, atau arsip sudah ada tanpa --force; kode keluar
1 bila gagal menulis; 0 selain itu. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# ------------------------------------------------------------------- memindah


def default_dir():
    return os.path.join(os.getcwd(), ".learning", "archive")


def entry_date(entry):
    if not isinstance(entry, dict):
        return None
    text = " ".join(str(entry.get("date") or "").split())
    if not DATE_RE.match(text):
        return None
    return ledger.parse_date(text)


def partition(entries, cutoff):
    """Kembalikan (catatan pindah, catatan tersisa) dengan urutan semula."""
    moved = []
    remain = []
    for entry in entries:
        value = entry_date(entry)
        if value is not None and value < cutoff:
            moved.append(entry)
        else:
            remain.append(entry)
    return moved, remain


# -------------------------------------------------------------------- laporan


def cmd_trim(args):
    before_text = " ".join(str(args.before or "").split())
    cutoff = (
        ledger.parse_date(before_text) if DATE_RE.match(before_text) else None
    )
    if cutoff is None:
        print(
            "ERROR tanggal --before tidak sah: %s (pakai YYYY-MM-DD)"
            % args.before,
            file=sys.stderr,
        )
        return 2

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    archive_dir = args.out_dir or default_dir()
    if not os.path.exists(archive_dir):
        print(
            "ERROR direktori arsip tidak ada: %s" % archive_dir,
            file=sys.stderr,
        )
        return 2
    if not os.path.isdir(archive_dir):
        print("ERROR bukan direktori: %s" % archive_dir, file=sys.stderr)
        return 2

    archive_path = os.path.join(
        archive_dir, "ledger-%s.jsonl" % before_text
    )
    if os.path.exists(archive_path) and not args.force:
        print(
            "ERROR arsip sudah ada: %s. Pakai --force untuk menimpa."
            % archive_path,
            file=sys.stderr,
        )
        return 2

    entries = ledger.read_entries(path)
    moved, remain = partition(entries, cutoff)

    print("== Pindah ledger %s (%d catatan)" % (path, len(entries)))
    print("   sebelum: %s" % before_text)
    print("   arsip: %s" % archive_path)
    print("   dipindahkan: %d | tersisa: %d" % (len(moved), len(remain)))

    if not moved:
        print("   tidak ada catatan yang dipindahkan; berkas tidak disentuh")
        return 0
    if args.check:
        print("   akan ditulis: %s" % archive_path)
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(archive_path, moved):
        return 1
    if not ledger.write_entries(path, remain):
        return 1
    print("   ditulis: %s" % archive_path)
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Pindahkan catatan ledger lama ke berkas arsip."
    )
    parser.add_argument(
        "--before",
        required=True,
        help="pindahkan catatan bertanggal sebelum tanggal ini (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--out-dir",
        help="direktori arsip (default: .learning/archive)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa arsip yang sudah ada",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana, tanpa menulis berkas",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_trim(args)


if __name__ == "__main__":
    sys.exit(main())
