#!/usr/bin/env python3
"""Tulis laporan belajar lengkap sebagai satu laporan Markdown dari ledger.

Pemakaian:
    python scripts/ledger_report.py [--file LEDGER] [--out BERKAS.md]

Laporan Markdown memuat empat bagian:
  - `## Temuan` — temuan keutuhan catatan dari `ledger_lint`
  - `## Kemajuan` — rekap kemajuan per bulan dari `progress`
  - `## Perbaikan` — rencana perbaikan yang bisa dirapikan dari `ledger_repair`
  - `## Ringkasan` — jumlah catatan, temuan, rencana, dan bulan

Tanpa --out, laporan dicetak ke stdout; dengan --out, laporan ditulis ke
berkas itu dan direktori induknya dibuat bila belum ada. Ledger hanya dibaca;
baris yang bukan JSON sah dilewati dengan peringatan ke stderr. Ledger yang
tidak ada digagalkan dengan pesan jelas dan kode keluar 2; berkas tujuan yang
gagal ditulis kode keluar 1. Hanya stdlib; Python 3.8+.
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
ledger_doctor = load_sibling("ledger_doctor")
progress = load_sibling("progress")


# -------------------------------------------------------------------- laporan


def month_block(report):
    """Bagian Markdown satu bulan, ditaruh sebagai subbagian di bawah Kemajuan."""
    lines = progress.month_section(report)
    lines[0] = "#" + lines[0]
    return lines


def render_markdown(path, entries, items, month_reports):
    """Kembalikan (teks Markdown, jumlah temuan, jumlah rencana)."""
    lines = [
        "# Laporan Belajar Ledger",
        "",
        "Ledger: %s (%d catatan)" % (path, len(entries)),
        "",
        "## Temuan",
        "",
    ]
    findings_total = 0
    for _key, entry_id, findings, _plans in items:
        for finding in findings:
            findings_total += 1
            lines.append("- [%s] %s" % (entry_id, finding))
    if not findings_total:
        lines.append("tidak ada temuan")
    lines.append("")

    lines += ["## Kemajuan", ""]
    if not month_reports:
        lines += ["belum ada catatan", ""]
    for report in month_reports:
        lines += month_block(report)

    lines += ["## Perbaikan", ""]
    plans_total = 0
    for _key, entry_id, _findings, plans in items:
        for plan in plans:
            plans_total += 1
            lines.append("- [%s] %s" % (entry_id, plan))
    if not plans_total:
        lines.append("tidak ada rencana perbaikan")
    lines.append("")

    lines += [
        "## Ringkasan",
        "",
        "catatan: %d | temuan: %d | rencana: %d | bulan: %d"
        % (len(entries), findings_total, plans_total, len(month_reports)),
    ]
    return "\n".join(lines) + "\n", findings_total, plans_total


def cmd_report(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    _repaired, items = ledger_doctor.analyze(entries)
    month_reports = progress.build_report(entries)
    text, findings, plans = render_markdown(
        path, entries, items, month_reports
    )

    if not args.out:
        sys.stdout.write(text)
        return 0
    if not progress.write_markdown(args.out, text):
        return 1
    print(
        "Laporan belajar: %s (%d catatan | %d temuan | %d rencana)"
        % (args.out, len(entries), findings, plans)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Tulis laporan belajar lengkap sebagai Markdown dari ledger."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--out",
        help="tulis laporan Markdown ke berkas ini (default: cetak ke stdout)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_report(args)


if __name__ == "__main__":
    sys.exit(main())
