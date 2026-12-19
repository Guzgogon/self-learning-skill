#!/usr/bin/env python3
"""Cadangkan ledger ke berkas bertanggal, atau daftar cadangan yang ada.

Pemakaian:
    python scripts/ledger_backup.py [--file LEDGER] [--out-dir DIR]
    python scripts/ledger_backup.py --list [--out-dir DIR]

Tanpa --list, skrip menyalin ledger ke direktori cadangan (default
`.learning/backups`) sebagai berkas `ledger-<YYYYMMDD-HHMMSS>.jsonl`, membuat
direktori cadangan bila belum ada, lalu mencetak lokasi berkas cadangan beserta
jumlah catatannya. Ledger asal hanya dibaca, tidak diubah.

Dengan --list, skrip membaca direktori cadangan dan mencetak tiap berkas
`ledger-<YYYYMMDD-HHMMSS>.jsonl` urut waktu beserta jumlah catatannya, lalu
ringkasan jumlah berkas dan catatan. Berkas lain di direktori cadangan dilewati.

Ledger yang tidak ada (tanpa --list), direktori cadangan yang tidak ada saat
--list, atau direktori cadangan yang bukan direktori digagalkan dengan pesan
jelas dan kode keluar 2. Gagal menyalin cadangan keluar dengan kode 1. Skrip
hanya membaca ledger; satu-satunya berkas yang ditulis adalah berkas cadangan.
Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import os
import re
import shutil
import sys

BACKUP_RE = re.compile(r"^ledger-(\d{8})-(\d{6})\.jsonl$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- membaca


def default_dir():
    return os.path.join(os.getcwd(), ".learning", "backups")


def backup_label(match):
    raw = match.group(1) + match.group(2)
    try:
        return dt.datetime.strptime(raw, "%Y%m%d%H%M%S").strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    except ValueError:
        return "%s-%s" % (match.group(1), match.group(2))


def list_backups(directory):
    """Kembalikan (label, nama, lokasi) tiap berkas cadangan, urut waktu."""
    found = []
    for name in os.listdir(directory):
        match = BACKUP_RE.match(name)
        if not match:
            continue
        path = os.path.join(directory, name)
        if not os.path.isfile(path):
            continue
        found.append((match.group(1) + match.group(2), backup_label(match),
                      name, path))
    found.sort(key=lambda item: (item[0], item[2]))
    return [(label, name, path) for _stamp, label, name, path in found]


# -------------------------------------------------------------------- laporan


def cmd_backup(args):
    backup_dir = args.out_dir or default_dir()
    if args.list:
        return cmd_list(backup_dir)

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    target = os.path.join(backup_dir, "ledger-%s.jsonl" % stamp)
    tmp = target + ".tmp"
    try:
        os.makedirs(backup_dir, exist_ok=True)
        shutil.copyfile(path, tmp)
        os.replace(tmp, target)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (target, exc), file=sys.stderr)
        return 1

    print("== Cadangkan ledger %s (%d catatan)" % (path, len(entries)))
    print("   cadangan: %s" % target)
    return 0


def cmd_list(backup_dir):
    if not os.path.exists(backup_dir):
        print(
            "ERROR direktori cadangan tidak ada: %s" % backup_dir,
            file=sys.stderr,
        )
        return 2
    if not os.path.isdir(backup_dir):
        print("ERROR bukan direktori: %s" % backup_dir, file=sys.stderr)
        return 2

    found = list_backups(backup_dir)
    print("== Daftar cadangan %s (%d berkas)" % (backup_dir, len(found)))
    if not found:
        print("   tidak ada berkas cadangan di sini")
        return 0

    total = 0
    for label, name, path in found:
        entries = ledger.read_entries(path)
        total += len(entries)
        print("   %s  %s  %d catatan" % (label, name, len(entries)))

    print("")
    print("== Ringkasan")
    print("   berkas: %d | catatan: %d" % (len(found), total))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Cadangkan ledger ke berkas bertanggal, atau daftar cadangan."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--out-dir",
        help="direktori cadangan (default: .learning/backups)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="tampilkan daftar cadangan urut waktu beserta jumlah catatannya",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_backup(args)


if __name__ == "__main__":
    sys.exit(main())
