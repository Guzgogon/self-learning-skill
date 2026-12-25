#!/usr/bin/env python3
"""Kembalikan catatan arsip `ledger-<tanggal>.jsonl` ke ledger.

Pemakaian:
    python scripts/ledger_untrim.py <arsip> [--file LEDGER] [--check]

Skrip membaca berkas arsip hasil `ledger_trim.py` lalu menambahkan catatannya
kembali ke ledger dengan id berikutnya; urutan catatan ledger yang sudah ada
tidak berubah.

Catatan yang id-nya sudah ada di ledger dilewati dan dilaporkan. Berkas arsip
hanya dibaca, tidak pernah ditulis. Dengan --check, hanya rencana yang
dilaporkan dan ledger tidak ditulis; tanpa catatan yang ditambahkan, ledger
tidak disentuh.

Ledger yang tidak ada atau arsip yang tidak ada digagalkan dengan kode keluar
2; ledger yang gagal ditulis kode keluar 1. Hanya stdlib; Python 3.8+.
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


# ------------------------------------------------------------------ kembalikan


def cmd_untrim(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2
    archive = args.archive
    if not os.path.isfile(archive):
        print("ERROR arsip tidak ditemukan: %s" % archive, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    archive_entries = ledger.read_entries(archive)

    taken = set()
    for entry in entries:
        if isinstance(entry, dict) and entry.get("id") is not None:
            taken.add(str(entry.get("id")))

    next_id = ledger.next_id([e for e in entries if isinstance(e, dict)])
    added = []
    skipped = []
    invalid = 0
    for entry in archive_entries:
        if not isinstance(entry, dict):
            invalid += 1
            continue
        archive_id = entry.get("id")
        key = str(archive_id) if archive_id is not None else ""
        if key and key in taken:
            skipped.append(key)
            continue
        restored = dict(entry)
        restored["id"] = next_id
        if "v" not in restored:
            restored["v"] = ledger.LEDGER_VERSION
        added.append(restored)
        next_id += 1

    print(
        "== Kembalikan ledger %s dari arsip %s (%d catatan)"
        % (path, archive, len(archive_entries))
    )
    for entry in added:
        print("   tambah: " + ledger.summarize(entry))
    for archive_id in skipped:
        print("   lewati: [%s] sudah ada di ledger" % archive_id)
    for _ in range(invalid):
        print("   lewati: baris bukan objek")
    print("")
    print("== Ringkasan")
    print(
        "   arsip: %d | ditambahkan: %d | dilewati: %d"
        % (len(archive_entries), len(added), len(skipped) + invalid)
    )
    if not added:
        print("   tidak ada yang ditambahkan; berkas tidak disentuh")
        return 0
    if args.check:
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(path, entries + added):
        return 1
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Kembalikan catatan arsip ledger ke ledger."
    )
    parser.add_argument(
        "archive", help="berkas arsip ledger-<tanggal>.jsonl yang dibaca"
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana tanpa menulis ledger",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_untrim(args)


if __name__ == "__main__":
    sys.exit(main())
