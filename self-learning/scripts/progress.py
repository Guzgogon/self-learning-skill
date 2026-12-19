#!/usr/bin/env python3
"""Rekap kemajuan belajar per bulan dari ledger.jsonl.

Pemakaian:
    python scripts/progress.py [--file LEDGER] [--month YYYY-MM]
                               [--out BERKAS.md]

Untuk setiap bulan di ledger, mencetak:
  - celah yang dipelajari bulan itu, beserta keputusan dan targetnya
  - jumlah keputusan: skill, patch, memory, none
  - sebaran keyakinan: A, B, C, U
  - Skill yang targetnya berubah: target Skill dengan decision patch, atau
    target Skill yang sudah punya catatan sejak bulan sebelumnya

Tanpa --month, semua bulan dicetak urut dari terlama.

Dengan --out, rekap yang sama ditulis sebagai berkas Markdown (judul, satu
bagian `## <bulan>` per bulan, dan bagian `## Ringkasan`); direktori induknya
dibuat bila belum ada. Keluaran stdout tetap sama, baik dengan maupun tanpa
--out. Ledger hanya dibaca; tidak ada yang diubah. Berkas tujuan yang gagal
ditulis digagalkan dengan kode keluar 1. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

DECISIONS = ("skill", "patch", "memory", "none")
CONFIDENCE = ("A", "B", "C", "U")
SKILL_DECISIONS = ("skill", "patch")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")
NO_DATE = "(tanpa tanggal)"


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# --------------------------------------------------------------------- rekap


def month_of(entry):
    value = str(entry.get("date") or "")
    if len(value) >= 7 and MONTH_RE.match(value[:7]):
        return value[:7]
    return NO_DATE


def id_key(entry):
    try:
        return (0, int(entry.get("id")), "")
    except (TypeError, ValueError):
        return (1, 0, str(entry.get("id") or ""))


def ordered(entries):
    """Urutkan catatan dari yang paling lama, supaya 'target berubah' bisa dilacak."""
    return sorted(entries, key=lambda entry: (month_of(entry), str(entry.get("date") or ""), id_key(entry)))


def tally(entries, field, known):
    """Hitung nilai field; kunci yang dikenal selalu muncul walau nol."""
    counts = {}
    for key in known:
        counts[key] = 0
    for entry in entries:
        value = str(entry.get(field) or "?")
        counts[value] = counts.get(value, 0) + 1
    ordered_counts = [(key, counts.pop(key, 0)) for key in known]
    ordered_counts.extend(sorted(counts.items()))
    return ordered_counts


def build_report(entries):
    """Kembalikan daftar rekap per bulan, urut dari bulan terlama."""
    months = []
    by_month = {}
    for entry in ordered(entries):
        month = month_of(entry)
        if month not in by_month:
            by_month[month] = []
            months.append(month)
        by_month[month].append(entry)

    reports = []
    seen_targets = set()
    for month in sorted(months):
        month_entries = by_month[month]
        changed = []
        for entry in month_entries:
            decision = str(entry.get("decision") or "")
            target = str(entry.get("target") or "").strip()
            if decision not in SKILL_DECISIONS or not target:
                continue
            if decision == "patch" or target in seen_targets:
                if target not in changed:
                    changed.append(target)
        for entry in month_entries:
            decision = str(entry.get("decision") or "")
            target = str(entry.get("target") or "").strip()
            if decision in SKILL_DECISIONS and target:
                seen_targets.add(target)
        reports.append({"month": month, "entries": month_entries, "changed": changed})
    return reports


# -------------------------------------------------------------------- laporan


def print_report(report):
    entries = report["entries"]
    print("== %s (%d catatan)" % (report["month"], len(entries)))
    print("   celah yang dipelajari:")
    for entry in entries:
        gap = " ".join(str(entry.get("gap") or "-").split())
        decision = entry.get("decision", "?")
        target = entry.get("target") or "-"
        print("      - %s  [%s -> %s]" % (gap, decision, target))
    print(
        "   keputusan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(entries, "decision", DECISIONS))
    )
    print(
        "   keyakinan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(entries, "confidence", CONFIDENCE))
    )
    changed = report["changed"]
    print("   Skill yang targetnya berubah: %s" % (", ".join(changed) if changed else "-"))
    print("")


def month_section(report):
    """Bagian Markdown untuk satu bulan."""
    entries = report["entries"]
    lines = ["## %s (%d catatan)" % (report["month"], len(entries)), ""]
    lines.append("- celah yang dipelajari:")
    for entry in entries:
        gap = " ".join(str(entry.get("gap") or "-").split())
        decision = entry.get("decision", "?")
        target = entry.get("target") or "-"
        lines.append("  - %s  [%s -> %s]" % (gap, decision, target))
    lines.append(
        "- keputusan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(entries, "decision", DECISIONS))
    )
    lines.append(
        "- keyakinan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(entries, "confidence", CONFIDENCE))
    )
    changed = report["changed"]
    lines.append(
        "- Skill yang targetnya berubah: %s"
        % (", ".join(changed) if changed else "-")
    )
    lines.append("")
    return lines


def render_markdown(path, reports):
    """Teks Markdown rekap kemajuan bulanan, sama dengan laporan stdout."""
    lines = ["# Laporan Kemajuan Belajar", "", "Ledger: %s" % path, ""]
    for report in reports:
        lines += month_section(report)
    shown = sum(len(report["entries"]) for report in reports)
    lines += [
        "## Ringkasan",
        "",
        "catatan: %d | bulan: %d" % (shown, len(reports)),
    ]
    return "\n".join(lines) + "\n"


def write_markdown(target, text):
    try:
        parent = os.path.dirname(os.path.abspath(target))
        os.makedirs(parent, exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (target, exc), file=sys.stderr)
        return False
    return True


def cmd_progress(args):
    path = args.file or ledger.default_path()
    entries = ledger.read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0

    reports = build_report(entries)
    if args.month:
        if not MONTH_RE.match(args.month):
            print("ERROR bulan harus berformat YYYY-MM: %s" % args.month, file=sys.stderr)
            return 2
        reports = [report for report in reports if report["month"] == args.month]
        if not reports:
            print("Belum ada catatan untuk bulan %s di %s" % (args.month, path))
            return 0

    for report in reports:
        print_report(report)
    shown = sum(len(report["entries"]) for report in reports)
    print("Ringkasan: %d catatan di %d bulan" % (shown, len(reports)))

    if args.out:
        text = render_markdown(path, reports)
        if not write_markdown(args.out, text):
            return 1
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Rekap kemajuan belajar per bulan dari ledger."
    )
    parser.add_argument("--file", help="lokasi ledger (default: .learning/ledger.jsonl)")
    parser.add_argument("--month", help="hanya cetak satu bulan, format YYYY-MM")
    parser.add_argument(
        "--out",
        help="tulis rekap Markdown ke berkas ini (direktori induk dibuat bila belum ada)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_progress(args)


if __name__ == "__main__":
    sys.exit(main())
