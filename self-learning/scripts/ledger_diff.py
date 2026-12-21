#!/usr/bin/env python3
"""Bandingkan dua ledger catatan belajar.

Pemakaian:
    python scripts/ledger_diff.py <ledger-kiri> <ledger-kanan>

Skrip membaca kedua ledger lalu menampilkan per id:
  - catatan yang hanya ada di ledger kiri;
  - catatan yang hanya ada di ledger kanan;
  - field yang berubah (gap, decision, target, confidence, date, note)
    beserta nilai lama dan baru.

Urutan laporan menurut id (id angka dulu, lalu id teks). Hanya field di atas
yang dibandingkan. Skrip hanya membaca kedua ledger dan tidak menulis apa pun;
baris yang bukan JSON sah dilewati dengan peringatan ke stderr. Ledger yang
tidak ada digagalkan dengan pesan jelas dan kode keluar 2. Kode keluar 1 bila
ada perbedaan, 0 bila kedua ledger sama. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

FIELDS = ("gap", "decision", "target", "confidence", "date", "note")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# ------------------------------------------------------------------- membaca


def text_of(value):
    return "" if value is None else str(value)


def shown(value):
    text = " ".join(text_of(value).split())
    return text if text else "-"


def shown_id(entry):
    value = entry.get("id")
    return "?" if value is None or str(value).strip() == "" else str(value)


def id_key(value):
    try:
        return (0, int(value), "")
    except (TypeError, ValueError):
        return (1, 0, str(value or ""))


def index_entries(entries):
    """Peta id -> catatan (kemunculan pertama); entri tanpa id dilewati."""
    table = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        value = entry.get("id")
        if value is None or str(value).strip() == "":
            continue
        key = str(value)
        if key not in table:
            table[key] = entry
    return table


def side_line(entry, label):
    return (
        "   [%s] %s: %s  gap=%s  decision=%s  target=%s  "
        "confidence=%s  note=%s"
        % (
            shown_id(entry),
            label,
            shown(entry.get("date")),
            shown(entry.get("gap")),
            shown(entry.get("decision")),
            shown(entry.get("target")),
            shown(entry.get("confidence")),
            shown(entry.get("note")),
        )
    )


# -------------------------------------------------------------------- laporan


def cmd_diff(args):
    for path in (args.left, args.right):
        if not os.path.isfile(path):
            print(
                "ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr
            )
            return 2

    entries_left = ledger.read_entries(args.left)
    entries_right = ledger.read_entries(args.right)
    left = index_entries(entries_left)
    right = index_entries(entries_right)

    print(
        "== Bandingkan ledger %s vs %s (%d + %d catatan)"
        % (args.left, args.right, len(entries_left), len(entries_right))
    )

    only_left = 0
    only_right = 0
    changed = 0
    field_changes = 0
    keys = sorted(set(left) | set(right), key=id_key)
    for key in keys:
        if key not in right:
            only_left += 1
            print(side_line(left[key], "hanya di kiri"))
            continue
        if key not in left:
            only_right += 1
            print(side_line(right[key], "hanya di kanan"))
            continue
        entry_changed = False
        for field in FIELDS:
            old = text_of(left[key].get(field))
            new = text_of(right[key].get(field))
            if old != new:
                entry_changed = True
                field_changes += 1
                print(
                    "   [%s] %s: %s -> %s"
                    % (shown_id(left[key]), field, shown(old), shown(new))
                )
        if entry_changed:
            changed += 1

    if not (only_left or only_right or changed):
        print("   tidak ada perbedaan")

    print("")
    print("== Ringkasan")
    print(
        "   catatan: %d + %d | hanya kiri: %d | hanya kanan: %d | "
        "berubah: %d | field: %d"
        % (
            len(entries_left),
            len(entries_right),
            only_left,
            only_right,
            changed,
            field_changes,
        )
    )
    return 1 if (only_left or only_right or changed) else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Bandingkan dua ledger catatan belajar."
    )
    parser.add_argument("left", help="ledger kiri")
    parser.add_argument("right", help="ledger kanan")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_diff(args)


if __name__ == "__main__":
    sys.exit(main())
