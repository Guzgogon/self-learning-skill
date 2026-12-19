#!/usr/bin/env python3
"""Periksa keutuhan catatan ledger.

Pemakaian:
    python scripts/ledger_lint.py [--file LEDGER] [--out BERKAS.md]

Skrip membaca ledger lalu mencetak temuan per catatan urut id:
  - id ganda
  - field wajib kosong: gap, decision, confidence
  - nilai decision atau confidence di luar daftar sah
  - tanggal yang bukan YYYY-MM-DD
  - entri tanpa target padahal keputusannya skill, patch, atau memory

Baris yang bukan JSON sah dilewati dengan peringatan ke stderr. Akhirnya dicetak
ringkasan jumlah catatan dan temuan. Dengan --out, temuan yang sama ditulis
sebagai berkas Markdown (judul, baris ledger dengan jumlah catatan dan temuan,
satu butir per temuan `- [<id>] <pesan>`, lalu bagian `## Ringkasan`);
direktori induknya dibuat bila belum ada. Keluaran stdout tetap sama, baik
dengan maupun tanpa --out. Skrip hanya membaca ledger; tidak ada catatan yang
ditulis atau diubah. Ledger yang tidak ada digagalkan dengan kode keluar 2,
berkas tujuan yang gagal ditulis kode keluar 1. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

DECISIONS = ("skill", "patch", "memory", "none")
CONFIDENCE = ("A", "B", "C", "U")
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


# -------------------------------------------------------------------- membaca


def id_key(entry):
    try:
        return (0, int(entry.get("id")), "")
    except (TypeError, ValueError):
        return (1, 0, str(entry.get("id") or ""))


def ordered(entries):
    return sorted(entries, key=id_key)


def shown_id(entry):
    value = entry.get("id")
    return "?" if value is None or str(value).strip() == "" else str(value)


def shown_date(value):
    return " ".join(str(value or "").split()) or "-"


def checks_for(entry, first_by_id):
    """Kembalikan daftar pesan temuan untuk satu entri."""
    findings = []
    entry_id = entry.get("id")

    key = str(entry_id)
    if entry_id is not None and str(entry_id).strip() != "":
        if key in first_by_id and first_by_id[key] is not entry:
            findings.append("id ganda (dengan [%s])" % shown_id(first_by_id[key]))

    gap = " ".join(str(entry.get("gap") or "").split())
    if not gap:
        findings.append("gap kosong")

    decision = str(entry.get("decision") or "").strip()
    if not decision:
        findings.append("decision kosong")
    elif decision not in DECISIONS:
        findings.append("decision tidak sah: %s" % decision)

    confidence = str(entry.get("confidence") or "").strip()
    if not confidence:
        findings.append("confidence kosong")
    elif confidence not in CONFIDENCE:
        findings.append("confidence tidak sah: %s" % confidence)

    raw_date = " ".join(str(entry.get("date") or "").split())
    if raw_date and (
        not DATE_RE.match(raw_date) or ledger.parse_date(raw_date) is None
    ):
        findings.append("tanggal tidak sah: %s" % shown_date(raw_date))

    target = " ".join(str(entry.get("target") or "").split())
    if decision in NEED_TARGET and not target:
        findings.append("target kosong untuk decision %s" % decision)

    return findings


# -------------------------------------------------------------------- laporan


def cmd_lint(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    records = [entry for entry in entries if isinstance(entry, dict)]

    first_by_id = {}
    for entry in records:
        value = entry.get("id")
        if value is None or str(value).strip() == "":
            continue
        key = str(value)
        if key not in first_by_id:
            first_by_id[key] = entry

    print("== Periksa ledger %s (%d catatan)" % (path, len(entries)))
    findings = []
    for entry in ordered(records):
        for finding in checks_for(entry, first_by_id):
            findings.append((shown_id(entry), finding))
    total = len(findings)
    for entry_id, finding in findings:
        print("   [%s] %s" % (entry_id, finding))
    if total == 0:
        print("   tidak ada temuan")

    print("")
    print("== Ringkasan")
    print("   catatan: %d | temuan: %d" % (len(entries), total))

    if args.out:
        text = render_markdown(path, len(entries), findings)
        if not write_markdown(args.out, text):
            return 1
    return 0


def render_markdown(path, total_entries, findings):
    """Teks Markdown temuan pemeriksaan ledger, sama dengan laporan stdout."""
    lines = [
        "# Periksa Ledger",
        "",
        "Ledger: %s (%d catatan, %d temuan)"
        % (path, total_entries, len(findings)),
        "",
    ]
    if not findings:
        lines += ["tidak ada temuan", ""]
    for entry_id, finding in findings:
        lines.append("- [%s] %s" % (entry_id, finding))
    if findings:
        lines.append("")
    lines += [
        "## Ringkasan",
        "",
        "catatan: %d | temuan: %d" % (total_entries, len(findings)),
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


def build_parser():
    parser = argparse.ArgumentParser(
        description="Periksa keutuhan catatan ledger."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--out",
        help="tulis laporan Markdown ke berkas ini (direktori induk dibuat bila belum ada)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_lint(args)


if __name__ == "__main__":
    sys.exit(main())
