#!/usr/bin/env python3
"""Gabungkan dua ledger jadi satu berkas tujuan.

Pemakaian:
    python scripts/ledger_merge.py <ledger-a> <ledger-b> --out <tujuan>
        [--check] [--force]

Skrip membaca kedua ledger lalu menulis satu ledger tujuan berisi semua catatan
ledger pertama ditambah catatan ledger kedua:
  - catatan dari ledger kedua ditambahkan dengan id berikutnya, urut seperti di
    ledger kedua
  - catatan yang kembar (gap, decision, target, date, dan confidence sama
    dengan catatan yang sudah ada) dilewati
  - catatan yang id aslinya bentrok dengan id yang sudah dipakai dilaporkan
    sebagai bentrok dan tetap mendapat id berikutnya

Ledger tujuan yang sudah ada ditolak kecuali dengan --force. Dengan --check,
hanya rencana penggabungan yang dilaporkan dan tidak ada berkas yang ditulis.
Kedua ledger asal hanya dibaca, tidak diubah. Ledger asal yang tidak ada atau
ledger tujuan yang gagal ditulis digagalkan dengan pesan jelas (kode keluar 2
untuk ledger asal tidak ada atau tujuan sudah ada tanpa --force, 1 untuk gagal
menulis). Hanya stdlib; Python 3.8+.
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
dedupe = load_sibling("ledger_dedupe")


# --------------------------------------------------------------------- gabung


def shown_id(entry):
    value = entry.get("id")
    return "?" if value is None or str(value).strip() == "" else str(value)


def id_key(entry):
    value = entry.get("id")
    if value is None or str(value).strip() == "":
        return None
    return str(value)


def merge_entries(entries_a, entries_b):
    """Kembalikan (entri hasil, aksi berurutan, jumlah bentrok)."""
    merged = list(entries_a)
    seen_keys = {}
    used_ids = set()
    for entry in entries_a:
        if not isinstance(entry, dict):
            continue
        seen_keys.setdefault(dedupe.entry_key(entry), entry)
        key = id_key(entry)
        if key is not None:
            used_ids.add(key)

    next_value = ledger.next_id(
        [entry for entry in entries_a if isinstance(entry, dict)]
    )
    actions = []
    conflicts = 0
    for entry in entries_b:
        if not isinstance(entry, dict):
            continue
        key = dedupe.entry_key(entry)
        if key in seen_keys:
            actions.append(("lewati", entry, seen_keys[key]))
            continue

        original = id_key(entry)
        updated = dict(entry)
        updated["id"] = next_value
        next_value += 1
        conflict = original is not None and original in used_ids
        used_ids.add(str(updated["id"]))
        seen_keys[key] = updated
        merged.append(updated)
        if conflict:
            conflicts += 1
            actions.append(("bentrok", entry, updated))
        else:
            actions.append(("tambah", entry, updated))
    return merged, actions, conflicts


# -------------------------------------------------------------------- laporan


def cmd_merge(args):
    path_a = args.ledger_a
    path_b = args.ledger_b
    for path in (path_a, path_b):
        if not os.path.isfile(path):
            print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
            return 2

    out = args.out
    if os.path.exists(out) and not args.force:
        print(
            "ERROR ledger tujuan sudah ada: %s. Pakai --force untuk menimpa."
            % out,
            file=sys.stderr,
        )
        return 2

    entries_a = ledger.read_entries(path_a)
    entries_b = ledger.read_entries(path_b)
    merged, actions, conflicts = merge_entries(entries_a, entries_b)

    print(
        "== Gabung ledger %s dari %s dan %s (%d + %d catatan)"
        % (out, path_a, path_b, len(entries_a), len(entries_b))
    )
    added = 0
    skipped = 0
    for kind, entry, updated in actions:
        if kind == "lewati":
            skipped += 1
            print(
                "   lewati: [%s] kembar dengan [%s]"
                % (shown_id(entry), shown_id(updated))
            )
        elif kind == "bentrok":
            added += 1
            print(
                "   bentrok: [%s] -> %s"
                % (shown_id(entry), ledger.summarize(updated))
            )
        else:
            added += 1
            print("   tambah: %s" % ledger.summarize(updated))

    print("")
    print("== Ringkasan")
    print(
        "   catatan: %d + %d | ditambahkan: %d | bentrok: %d | dilewati: %d | hasil: %d"
        % (
            len(entries_a),
            len(entries_b),
            added,
            conflicts,
            skipped,
            len(merged),
        )
    )

    if args.check:
        print("   akan ditulis: %s" % out)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(out, merged):
        return 1
    print("   ditulis: %s" % out)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Gabungkan dua ledger jadi satu berkas tujuan."
    )
    parser.add_argument("ledger_a", help="ledger pertama yang dibaca")
    parser.add_argument(
        "ledger_b", help="ledger kedua yang catatannya ditambahkan"
    )
    parser.add_argument(
        "--out", required=True, help="berkas ledger tujuan hasil penggabungan"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana, tanpa menulis ledger tujuan",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa ledger tujuan yang sudah ada",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_merge(args)


if __name__ == "__main__":
    sys.exit(main())
