#!/usr/bin/env python3
"""Hapus satu catatan ledger berdasarkan id.

Pemakaian:
    python scripts/ledger_delete.py <id> [--file LEDGER] [--check]

Menghapus catatan ber-id itu saja dari ledger; baris lain dan urutannya tidak
diubah. Id yang tidak ada ditolak dengan pesan jelas sebelum apa pun ditulis.

Dengan --check, hanya rencana penghapusan yang dilaporkan dan ledger tidak
ditulis; skrip hanya membaca berkas saat itu. Tanpa --check, ledger ditulis
ulang tanpa catatan itu.

Keluar dengan kode 2 bila ledger tidak ada atau id tidak ditemukan, kode 1 bila
ledger gagal ditulis, 0 selain itu. Hanya stdlib; Python 3.8+.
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


# -------------------------------------------------------------------- menghapus


def cmd_delete(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    match = None
    for entry in entries:
        if isinstance(entry, dict) and str(entry.get("id")) == str(args.id):
            match = entry
            break
    if match is None:
        print(
            "ERROR id %s tidak ditemukan di %s" % (args.id, path),
            file=sys.stderr,
        )
        return 2

    remaining = [entry for entry in entries if entry is not match]
    print("== Hapus catatan [%s] di %s" % (match.get("id", args.id), path))
    print("   " + ledger.summarize(match))
    print("")
    print("== Ringkasan")
    print("   catatan: %d | tersisa: %d" % (len(entries), len(remaining)))

    if args.check:
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(path, remaining):
        return 1
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Hapus satu catatan ledger berdasarkan id."
    )
    parser.add_argument("id", help="id catatan yang dihapus")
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
    return cmd_delete(args)


if __name__ == "__main__":
    sys.exit(main())
