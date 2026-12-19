#!/usr/bin/env python3
"""Ekspor seluruh catatan ledger sebagai satu halaman Markdown bertabel.

Pemakaian:
    python scripts/ledger_export.py [--file LEDGER] [--out BERKAS.md]
                                    [--from YYYY-MM-DD] [--to YYYY-MM-DD]

Halaman Markdown memuat judul, baris ledger, lalu tabel dengan kolom id,
tanggal, keputusan, target, keyakinan, celah, dan catatan — satu baris per
catatan, urut seperti di ledger. Tanda pipa di dalam sel di-escape agar tabel
tetap utuh; sel kosong ditulis `-`.

Dengan --from dan/atau --to, tabel hanya memuat catatan yang tanggalnya di
antara kedua batas (inklusif, format YYYY-MM-DD, batas boleh salah satu atau
keduanya); entri tanpa tanggal yang sah tidak masuk rentang. Tanpa batas, tabel
tetap memuat seluruh catatan seperti biasa.

Tanpa --out, halaman Markdown dicetak ke stdout. Dengan --out, halaman ditulis
ke berkas itu, direktori induknya dibuat bila belum ada, lalu direktori tujuan
disebut di layar.

Ledger hanya dibaca; keterangan yang bukan JSON sah dilewati (dengan peringatan
di stderr). Ledger yang tidak ada, tanggal batas yang tidak sah, dan batas
terbalik digagalkan dengan kode keluar 2; berkas tujuan yang gagal ditulis kode
keluar 1. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

COLUMNS = ("id", "tanggal", "keputusan", "target", "keyakinan", "celah", "catatan")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- ekspor


def cell(value):
    """Isi sel tabel: spasi dirapikan, pipa di-escape, kosong ditulis `-`."""
    text = " ".join(str(value or "").split())
    if not text:
        return "-"
    return text.replace("|", "\\|")


def row_of(entry):
    return [
        cell(entry.get("id")),
        cell(entry.get("date")),
        cell(entry.get("decision")),
        cell(entry.get("target")),
        cell(entry.get("confidence")),
        cell(entry.get("gap")),
        cell(entry.get("note")),
    ]


def render_export(path, entries):
    records = [entry for entry in entries if isinstance(entry, dict)]
    lines = [
        "# Ekspor Ledger",
        "",
        "Ledger: %s (%d catatan)" % (path, len(records)),
        "",
        "| " + " | ".join(COLUMNS) + " |",
        "|" + "|".join(["---"] * len(COLUMNS)) + "|",
    ]
    for entry in records:
        lines.append("| " + " | ".join(row_of(entry)) + " |")
    return "\n".join(lines) + "\n"


def write_page(target, text):
    try:
        parent = os.path.dirname(os.path.abspath(target))
        os.makedirs(parent, exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (target, exc), file=sys.stderr)
        return False
    return True


# -------------------------------------------------------------------- rentang


def parse_bound(value, flag):
    """Kembalikan (tanggal, None) atau (None, pesan galat)."""
    if value is None:
        return None, None
    text = " ".join(str(value).split())
    if not DATE_RE.match(text) or ledger.parse_date(text) is None:
        return None, "ERROR tanggal %s tidak sah: %s (pakai YYYY-MM-DD)" % (
            flag,
            value,
        )
    return ledger.parse_date(text), None


def entry_date(entry):
    """Tanggal ISO entri dari `date`, lalu `verified`; None bila tidak sah."""
    for field in ("date", "verified"):
        parsed = ledger.parse_date(entry.get(field))
        if parsed is not None:
            return parsed
    return None


def in_range(entries, start, end):
    """Catatan bertanggal di antara start dan end (inklusif), urut seperti di ledger."""
    picked = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        parsed = entry_date(entry)
        if parsed is None:
            continue
        if start is not None and parsed < start:
            continue
        if end is not None and parsed > end:
            continue
        picked.append(entry)
    return picked


def cmd_export(args):
    start, problem = parse_bound(args.from_date, "--from")
    if problem:
        print(problem, file=sys.stderr)
        return 2
    end, problem = parse_bound(args.to_date, "--to")
    if problem:
        print(problem, file=sys.stderr)
        return 2
    if start is not None and end is not None and start > end:
        print(
            "ERROR batas terbalik: --from %s lebih dari --to %s"
            % (start.isoformat(), end.isoformat()),
            file=sys.stderr,
        )
        return 2

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0
    if start is not None or end is not None:
        entries = in_range(entries, start, end)

    text = render_export(path, entries)
    if not args.out:
        sys.stdout.write(text)
        return 0

    if not write_page(args.out, text):
        return 1
    records = [entry for entry in entries if isinstance(entry, dict)]
    print("Ekspor ledger: %d catatan" % len(records))
    print("   berkas: %s" % args.out)
    print("   direktori: %s" % os.path.dirname(os.path.abspath(args.out)))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Ekspor seluruh catatan ledger sebagai halaman Markdown bertabel."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--out",
        help="tulis halaman Markdown ke berkas ini (default: cetak ke stdout)",
    )
    parser.add_argument(
        "--from",
        dest="from_date",
        help="batas awal tanggal, format YYYY-MM-DD (inklusif)",
    )
    parser.add_argument(
        "--to",
        dest="to_date",
        help="batas akhir tanggal, format YYYY-MM-DD (inklusif)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_export(args)


if __name__ == "__main__":
    sys.exit(main())
