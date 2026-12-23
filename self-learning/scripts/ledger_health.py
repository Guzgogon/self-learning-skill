#!/usr/bin/env python3
"""Papan kesehatan ledger satu perintah.

Pemakaian:
    python scripts/ledger_health.py [--file LEDGER] [--days 90]

Skrip membaca ledger lalu menyusun satu papan per catatan yang menggabungkan:
  - temuan keutuhan catatan (`ledger_lint`);
  - antrean verifikasi: confidence `U`, belum punya `verified`, atau `verified`
    lebih dari `--days` hari (default 90);
  - rencana perbaikan yang bisa dirapikan (`ledger_repair`).

Tiap catatan ditandai `[!]` bila ada temuan atau rencana dan `[?]` bila hanya
perlu verifikasi. Catatan yang tidak punya ketiganya tidak ditampilkan. Catatan
diurutkan dari yang paling menghambat: punya temuan dan rencana, lalu temuan,
lalu rencana, lalu hanya perlu verifikasi; dalam tingkat yang sama, jumlah
temuan dan rencana lebih banyak lebih dulu, lalu id.

Skrip ditutup ringkasan jumlah catatan, temuan, antrean, dan rencana. Hanya
membaca ledger; ledger yang tidak ada digagalkan dengan pesan jelas dan kode
keluar 2. Kode keluar 1 bila ada temuan atau catatan yang perlu diverifikasi,
0 selain itu. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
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
ledger_lint = load_sibling("ledger_lint")
ledger_repair = load_sibling("ledger_repair")
ledger_queue = load_sibling("ledger_queue")


# ------------------------------------------------------------------- memeriksa


def shown(value):
    text = " ".join(str("" if value is None else value).split())
    return text if text else "-"


def shown_id(entry):
    value = entry.get("id")
    return "?" if value is None or str(value).strip() == "" else str(value)


def id_key(entry):
    try:
        return (0, int(entry.get("id")), "")
    except (TypeError, ValueError):
        return (1, 0, str(entry.get("id") or ""))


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


def queue_reasons(entry, today, days):
    reasons = []
    confidence = str(entry.get("confidence") or "").strip()
    if confidence == "U":
        reasons.append("confidence U")
    verified = ledger_queue.verified_date(entry)
    if verified is None:
        reasons.append("belum punya verified")
    elif verified < today - dt.timedelta(days=days):
        reasons.append("verified lebih dari %d hari" % days)
    return reasons


def collect(entries, today, days):
    """Kembalikan daftar (entri, temuan, alasan antrean, rencana) paling menghambat."""
    records = [entry for entry in entries if isinstance(entry, dict)]
    first = first_by_id(records)
    highest = ledger_repair.highest_id(records)
    seen = set()
    items = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        _updated, plans = ledger_repair.repairs_for(entry)
        raw_id = entry.get("id")
        key = None
        if raw_id is not None and str(raw_id).strip() != "":
            key = str(raw_id)
        if key is not None:
            if key in seen:
                highest += 1
                plans.append(
                    "id: %s -> %s (id ganda)"
                    % (shown_id(entry), highest)
                )
            else:
                seen.add(key)
        findings = ledger_lint.checks_for(entry, first)
        reasons = queue_reasons(entry, today, days)
        if findings or reasons or plans:
            items.append((entry, findings, reasons, plans))

    def severity(item):
        entry, findings, reasons, plans = item
        if findings and plans:
            tier = 0
        elif findings:
            tier = 1
        elif plans:
            tier = 2
        else:
            tier = 3
        return (tier, -(len(findings) + len(plans)), id_key(entry))

    items.sort(key=severity)
    return items


# -------------------------------------------------------------------- laporan


def cmd_health(args):
    if args.days < 0:
        print("ERROR --days tidak boleh negatif", file=sys.stderr)
        return 2
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    items = collect(entries, dt.date.today(), args.days)

    print("== Papan kesehatan ledger %s (hari %d)" % (path, args.days))
    if not items:
        print("   tidak ada catatan yang perlu perhatian")
    findings_total = 0
    queue_total = 0
    plans_total = 0
    for entry, findings, reasons, plans in items:
        marker = "[!]" if (findings or plans) else "[?]"
        print("   %s %s" % (marker, ledger.summarize(entry)))
        for finding in findings:
            findings_total += 1
            print("       temuan: %s" % finding)
        if reasons:
            queue_total += 1
            for reason in reasons:
                print("       antrean: %s" % reason)
        for plan in plans:
            plans_total += 1
            print("       rencana: %s" % plan)

    print("")
    print("== Ringkasan")
    print(
        "   catatan: %d | temuan: %d | antrean: %d | rencana: %d"
        % (len(entries), findings_total, queue_total, plans_total)
    )
    return 1 if (findings_total or queue_total) else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Papan kesehatan ledger satu perintah."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="batas umur verifikasi, hari (default 90)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_health(args)


if __name__ == "__main__":
    sys.exit(main())
