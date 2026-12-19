#!/usr/bin/env python3
"""Sunting satu catatan ledger berdasarkan id.

Pemakaian:
    python scripts/ledger_edit.py <id> [--file LEDGER]
        [--gap TEKS] [--decision skill|patch|memory|none]
        [--target NAMA] [--confidence A|B|C|U] [--note TEKS] [--check]

Hanya field yang diberikan yang diubah pada catatan ber-id itu; baris lain di
ledger tidak diubah dan urutannya tetap. `gap` dan `note` dirapikan spasinya
seperti saat menambah catatan. Keputusan `skill`, `patch`, atau `memory` butuh
`--target` (dari field yang sudah ada atau dari `--target` baru).

Tanpa field yang diberikan, tidak ada yang diubah dan ledger tidak disentuh.
Dengan --check, hanya rencana perubahan yang dilaporkan dan tidak ada berkas
yang ditulis.

Keluar dengan kode 2 bila ledger tidak ada, id tidak ditemukan, atau keputusan
butuh target; kode 1 bila ledger gagal ditulis; 0 selain itu. Hanya stdlib;
Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

DECISIONS = ("skill", "patch", "memory", "none")
CONFIDENCE = ("A", "B", "C", "U")
FIELDS = ("gap", "decision", "target", "confidence", "note")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- menyunting


def collapse(value):
    return " ".join(str(value or "").split())


def shown(value):
    text = collapse(value)
    return text if text else "-"


def requested_changes(args):
    """Kembalikan daftar (field, nilai baru) hanya untuk field yang diberikan."""
    values = {
        "gap": args.gap,
        "decision": args.decision,
        "target": args.target,
        "confidence": args.confidence,
        "note": args.note,
    }
    changes = []
    for field in FIELDS:
        if values[field] is None:
            continue
        value = values[field]
        if field in ("gap", "note"):
            value = collapse(value)
        elif field == "target":
            value = collapse(value)
        changes.append((field, value))
    return changes


# -------------------------------------------------------------------- laporan


def cmd_edit(args):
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

    changes = requested_changes(args)
    updated = dict(match)
    for field, value in changes:
        updated[field] = value

    decision = str(updated.get("decision") or "")
    target = collapse(updated.get("target"))
    if decision in ("skill", "patch", "memory") and not target:
        print(
            "ERROR keputusan '%s' butuh --target" % decision,
            file=sys.stderr,
        )
        return 2

    diffs = [
        (field, match.get(field), value)
        for field, value in changes
        if str(match.get(field) or "") != str(value or "")
    ]

    print("== Sunting catatan [%s] di %s" % (match.get("id", args.id), path))
    if not diffs:
        print("   tidak ada perubahan; berkas tidak disentuh")
    for field, old, new in diffs:
        print("   %s: %s -> %s" % (field, shown(old), shown(new)))

    print("")
    print("== Ringkasan")
    print("   id: %s | field: %d" % (match.get("id", args.id), len(diffs)))
    if not diffs:
        return 0
    if args.check:
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0

    replaced = [updated if entry is match else entry for entry in entries]
    if not ledger.write_entries(path, replaced):
        return 1
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Sunting satu catatan ledger berdasarkan id."
    )
    parser.add_argument("id", help="id catatan yang disunting")
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument("--gap", help="celah baru untuk catatan ini")
    parser.add_argument("--decision", choices=DECISIONS, help="keputusan baru")
    parser.add_argument("--target", help="target baru (nama Skill atau kunci memori)")
    parser.add_argument(
        "--confidence", choices=CONFIDENCE, help="keyakinan baru"
    )
    parser.add_argument("--note", help="catatan singkat baru")
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana tanpa menulis ledger",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_edit(args)


if __name__ == "__main__":
    sys.exit(main())
