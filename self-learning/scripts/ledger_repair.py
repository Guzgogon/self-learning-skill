#!/usr/bin/env python3
"""Perbaiki catatan ledger yang rusak tanpa menebak.

Pemakaian:
    python scripts/ledger_repair.py [--file LEDGER] [--fix] [--check]

Skrip membaca ledger lalu merapikan temuan yang bisa diperbaiki tanpa menebak:
  - spasi berurutan di gap, target, dan note dirapikan menjadi satu spasi
  - confidence kosong diisi U dan decision kosong diisi none
  - tanggal yang bukan YYYY-MM-DD yang sah diganti kosong
  - entri tanpa target ber-decision skill, patch, atau memory diturunkan
    menjadi none
  - entri yang id-nya ganda diberi id baru di akhir, setelah id tertinggi

Tanpa --fix, skrip hanya melaporkan rencana dan ledger tidak disentuh. Dengan
--fix, ledger ditulis ulang dengan perbaikan itu; dengan --fix --check, rencana
hanya dilaporkan dan ledger tidak ditulis. Urutan baris dan entri yang tidak
rusak tidak diubah. Baris yang bukan JSON sah dilewati dengan peringatan ke
stderr. Ledger yang tidak ada digagalkan dengan kode keluar 2, ledger yang gagal
ditulis kode keluar 1. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

NEED_TARGET = ("skill", "patch", "memory")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# ------------------------------------------------------------------- perbaikan


def collapse(value):
    return " ".join(str("" if value is None else value).split())


def shown(value):
    text = collapse(value)
    return text if text else "-"


def shown_raw(value):
    text = "" if value is None else str(value)
    return text if text else "-"


def shown_id(entry):
    value = entry.get("id")
    return "?" if value is None or str(value).strip() == "" else str(value)


def highest_id(records):
    highest = 0
    for entry in records:
        try:
            highest = max(highest, int(entry.get("id")))
        except (TypeError, ValueError):
            continue
    return highest


def repairs_for(entry):
    """Kembalikan (entri baru, daftar pesan) tanpa mengubah entri asal."""
    updated = dict(entry)
    messages = []

    for field in ("gap", "target", "note"):
        raw = entry.get(field)
        raw_text = "" if raw is None else str(raw)
        collapsed = collapse(raw)
        if raw_text != collapsed:
            updated[field] = collapsed
            messages.append(
                "%s: %s -> %s" % (field, shown_raw(raw), shown(collapsed))
            )

    confidence = entry.get("confidence")
    if not str("" if confidence is None else confidence).strip():
        updated["confidence"] = "U"
        messages.append("confidence: %s -> U" % shown_raw(confidence))

    decision = entry.get("decision")
    if not str("" if decision is None else decision).strip():
        updated["decision"] = "none"
        messages.append("decision: %s -> none" % shown_raw(decision))

    raw_date = collapse(entry.get("date"))
    if raw_date and (
        not DATE_RE.match(raw_date) or ledger.parse_date(raw_date) is None
    ):
        updated["date"] = ""
        messages.append("tanggal: %s -> -" % shown(raw_date))

    decision_text = str(updated.get("decision") or "").strip()
    target = collapse(updated.get("target"))
    if decision_text in NEED_TARGET and not target:
        updated["decision"] = "none"
        messages.append(
            "decision: %s -> none (target kosong)" % decision_text
        )

    return updated, messages


# -------------------------------------------------------------------- laporan


def cmd_repair(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    records = [entry for entry in entries if isinstance(entry, dict)]
    highest = highest_id(records)

    print("== Perbaiki ledger %s (%d catatan)" % (path, len(entries)))
    seen = set()
    repaired = []
    actions = []
    changed_entries = 0
    for entry in entries:
        if not isinstance(entry, dict):
            repaired.append(entry)
            continue
        updated, messages = repairs_for(entry)
        entry_id = shown_id(entry)

        raw_id = entry.get("id")
        key = None
        if raw_id is not None and str(raw_id).strip() != "":
            key = str(raw_id)
        if key is not None:
            if key in seen:
                highest += 1
                updated["id"] = highest
                messages.append(
                    "id: %s -> %s (id ganda)" % (shown_id(entry), highest)
                )
            else:
                seen.add(key)

        if messages:
            changed_entries += 1
            for message in messages:
                actions.append((entry_id, message))
        repaired.append(updated)

    if not actions:
        print("   tidak ada yang perlu diperbaiki")
    for entry_id, message in actions:
        print("   [%s] %s" % (entry_id, message))

    print("")
    print("== Ringkasan")
    print(
        "   catatan: %d | diubah: %d | perubahan: %d"
        % (len(entries), changed_entries, len(actions))
    )

    if not args.fix:
        return 0
    if not actions:
        print("   tidak ada yang diperbaiki; berkas tidak disentuh")
        return 0
    if args.check:
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(path, repaired):
        return 1
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Perbaiki catatan ledger yang rusak tanpa menebak."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="tulis ulang ledger dengan perbaikan itu (tanpa ini hanya rencana)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="dengan --fix: hanya laporkan rencana, tanpa menulis ledger",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_repair(args)


if __name__ == "__main__":
    sys.exit(main())
