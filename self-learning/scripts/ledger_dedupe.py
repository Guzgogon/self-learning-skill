#!/usr/bin/env python3
"""Temukan (dan hapus bila diminta) catatan ledger yang kembar.

Pemakaian:
    python scripts/ledger_dedupe.py [--file LEDGER] [--remove] [--check]

Catatan dianggap kembar bila `gap`, `decision`, `target`, `date`, dan
`confidence`-nya sama. Skrip mencetak tiap catatan kembar urut id, menyebut id
yang dianggap duplikat beserta id pertama yang dipertahankan.

Tanpa --remove, skrip hanya membaca. Dengan --remove, ledger ditulis ulang tanpa
baris kembar: id pertama tiap kelompok dipertahankan, id kembarnya dibuang, dan
urutan baris lain tidak berubah. Dengan --remove --check, hanya rencana yang
dilaporkan dan tidak ada berkas yang ditulis.

Keluar dengan kode 2 bila ledger tidak ada, 1 bila ledger gagal ditulis, 0
selain itu. Hanya stdlib; Python 3.8+.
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


def text_of(value):
    return " ".join(str(value or "").split())


def entry_key(entry):
    """Kunci pembanding kembar: gap, decision, target, date, confidence."""
    return (
        text_of(entry.get("gap")),
        str(entry.get("decision") or ""),
        text_of(entry.get("target")),
        str(entry.get("date") or ""),
        str(entry.get("confidence") or ""),
    )


def id_key(entry):
    try:
        return (0, int(entry.get("id")), "")
    except (TypeError, ValueError):
        return (1, 0, str(entry.get("id") or ""))


def find_duplicates(entries):
    """Kembalikan daftar (entri duplikat, entri pertama yang dipertahankan), urut id."""
    first_by_key = {}
    duplicates = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        key = entry_key(entry)
        if key not in first_by_key:
            first_by_key[key] = entry
        else:
            duplicates.append((entry, first_by_key[key]))
    duplicates.sort(key=lambda pair: (id_key(pair[0]), id_key(pair[1])))
    return duplicates


def without_duplicates(entries, duplicates):
    """Entri yang dipertahankan: semua duplikat dibuang, id pertamanya tetap."""
    drop = set()
    for entry, _kept in duplicates:
        drop.add(id(entry))
    return [entry for entry in entries
            if not isinstance(entry, dict) or id(entry) not in drop]


# -------------------------------------------------------------------- laporan


def print_duplicate(entry, kept):
    print(
        "   [%s] duplikat dari [%s]  %s  gap=%s  decision=%s  target=%s  confidence=%s"
        % (
            entry.get("id", "?"),
            kept.get("id", "?"),
            entry.get("date", "-"),
            text_of(entry.get("gap")) or "-",
            entry.get("decision", "-"),
            text_of(entry.get("target")) or "-",
            entry.get("confidence", "-"),
        )
    )


def cmd_dedupe(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0

    duplicates = find_duplicates(entries)
    print("== Catatan kembar %s (%d kembar)" % (path, len(duplicates)))
    if not duplicates:
        print("   tidak ada catatan kembar")
    for entry, kept in duplicates:
        print_duplicate(entry, kept)

    kept_entries = without_duplicates(entries, duplicates)
    remaining = [entry for entry in entries if isinstance(entry, dict)]
    print("")
    print("== Ringkasan")
    print(
        "   catatan: %d | kembar: %d | tersisa: %d"
        % (len(entries), len(duplicates), len(remaining) - len(duplicates))
    )

    if not args.remove:
        return 0
    if not duplicates:
        print("   tidak ada yang dihapus; berkas tidak disentuh")
        return 0
    if args.check:
        print("   akan dihapus: %d catatan" % len(duplicates))
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(path, kept_entries):
        return 1
    print("   dihapus: %d catatan" % len(duplicates))
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Temukan catatan ledger yang kembar."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--remove",
        action="store_true",
        help="tulis ulang ledger tanpa baris kembar (id pertama dipertahankan)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="dengan --remove: hanya laporkan rencana, tanpa menulis berkas",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_dedupe(args)


if __name__ == "__main__":
    sys.exit(main())
