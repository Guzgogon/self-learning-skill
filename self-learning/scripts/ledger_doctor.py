#!/usr/bin/env python3
"""Periksa keutuhan ledger lalu rencanakan perbaikan dalam satu laporan.

Pemakaian:
    python scripts/ledger_doctor.py [--file LEDGER] [--fix]

Tanpa --fix, skrip hanya membaca ledger: menjalankan pemeriksaan keutuhan
seperti `ledger_lint` lalu merencanakan perbaikan seperti `ledger_repair` dalam
satu laporan per catatan, beserta ringkasan jumlah temuan dan rencana. Ledger
tidak ditulis.

Dengan --fix, rencana perbaikan diterapkan ke ledger (bila ada rencana), lalu
ledger diperiksa ulang dan temuan yang tersisa dilaporkan. Ledger asal hanya
dibaca; satu-satunya berkas yang ditulis adalah ledger itu sendiri.

Kode keluar 2 bila ledger tidak ada, 1 bila masih ada temuan atau ledger gagal
ditulis, 0 selain itu. Hanya stdlib; Python 3.8+.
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
lint = load_sibling("ledger_lint")
repair = load_sibling("ledger_repair")


# ------------------------------------------------------------------ memeriksa


def first_by_id(records):
    first = {}
    for entry in records:
        value = entry.get("id")
        if value is None or str(value).strip() == "":
            continue
        key = str(value)
        if key not in first:
            first[key] = entry
    return first


def analyze(entries):
    """Kembalikan (entri hasil rencana, daftar per catatan) untuk laporan."""
    records = [entry for entry in entries if isinstance(entry, dict)]
    first = first_by_id(records)
    highest = repair.highest_id(records)
    seen = set()
    repaired = []
    items = []
    for entry in entries:
        if not isinstance(entry, dict):
            repaired.append(entry)
            continue
        updated, plans = repair.repairs_for(entry)
        raw_id = entry.get("id")
        key = None
        if raw_id is not None and str(raw_id).strip() != "":
            key = str(raw_id)
        if key is not None:
            if key in seen:
                highest += 1
                updated["id"] = highest
                plans.append(
                    "id: %s -> %s (id ganda)"
                    % (lint.shown_id(entry), highest)
                )
            else:
                seen.add(key)
        findings = lint.checks_for(entry, first)
        if findings or plans:
            items.append(
                (lint.id_key(entry), lint.shown_id(entry), findings, plans)
            )
        repaired.append(updated)
    items.sort(key=lambda item: item[0])
    return repaired, items


def remaining_findings(entries):
    records = [entry for entry in entries if isinstance(entry, dict)]
    first = first_by_id(records)
    found = []
    for entry in records:
        for finding in lint.checks_for(entry, first):
            found.append(
                (lint.id_key(entry), lint.shown_id(entry), finding)
            )
    found.sort(key=lambda item: item[0])
    return found


# -------------------------------------------------------------------- laporan


def cmd_doctor(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    repaired, items = analyze(entries)

    print("== Dokter ledger %s (%d catatan)" % (path, len(entries)))
    total_findings = 0
    total_plans = 0
    if not items:
        print("   tidak ada temuan atau rencana perbaikan")
    for _key, entry_id, findings, plans in items:
        for finding in findings:
            total_findings += 1
            print("   [%s] %s" % (entry_id, finding))
        for plan in plans:
            total_plans += 1
            print("   [%s] rencana: %s" % (entry_id, plan))

    if not args.fix:
        print("")
        print("== Ringkasan")
        print(
            "   catatan: %d | temuan: %d | rencana: %d"
            % (len(entries), total_findings, total_plans)
        )
        return 1 if total_findings else 0

    written = False
    if total_plans:
        if not ledger.write_entries(path, repaired):
            return 1
        written = True

    left = remaining_findings(repaired)
    print("")
    print("== Periksa ulang ledger %s (%d catatan)" % (path, len(repaired)))
    if not left:
        print("   tidak ada temuan tersisa")
    for _key, entry_id, finding in left:
        print("   [%s] %s" % (entry_id, finding))

    print("")
    print("== Ringkasan")
    print(
        "   catatan: %d | temuan: %d | rencana: %d | tersisa: %d"
        % (len(entries), total_findings, total_plans, len(left))
    )
    if written:
        print("   ditulis: %s" % path)
    else:
        print("   tidak ada perbaikan yang perlu ditulis; berkas tidak disentuh")
    return 1 if left else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Periksa keutuhan ledger lalu rencanakan perbaikan."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="terapkan rencana perbaikan ke ledger lalu periksa ulang",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_doctor(args)


if __name__ == "__main__":
    sys.exit(main())
