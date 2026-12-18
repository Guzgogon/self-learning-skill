#!/usr/bin/env python3
"""Audit tabel ## Sumber semua Skill dalam satu direktori pustaka.

Pemakaian:
    python scripts/source_audit.py <dir-pustaka> [--max-age 90]

Untuk setiap Skill di direktori pustaka, skrip membaca tabel ## Sumber dan
menandai baris yang:
  - berlabel keyakinan U (belum terbukti)
  - tanpa sumber, atau sumbernya masih placeholder
  - tanpa tanggal yang sah
  - tanggalnya lebih dari --max-age hari (default 90)

Setiap baris yang ditandai diberi usulan pemeriksaan ulang: buka ulang URL
sumbernya, jalankan ulang probe yang tercatat, atau cari sumber/probe baru bila
sumbernya belum ada. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import os
import re
import sys

SUMBER_RE = re.compile(r"^#+\s*(sumber|sources|provenance)\b", re.IGNORECASE)
EMPTY_VALUES = ("", "-", "—", "–")

# Nama kolom yang dikenal; urutan cadangan dipakai bila header tak terbaca.
COLUMN_ALIASES = {
    "klaim": ("klaim", "claim"),
    "sumber": ("sumber", "source"),
    "tanggal": ("tanggal", "date"),
    "keyakinan": ("keyakinan", "confidence"),
}
DEFAULT_COLUMNS = {"klaim": 0, "sumber": 1, "tanggal": 2, "keyakinan": 4}

TRIM_CLAIM = 120


# -------------------------------------------------------------------- membaca


def parse_table(text):
    """Kembalikan (header, rows) tabel ## Sumber; (None, []) bila bagiannya tidak ada."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if SUMBER_RE.match(line.strip()):
            start = index + 1
            break
    if start is None:
        return None, []

    header = None
    rows = []
    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("#"):
            break
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        if header is None:
            header = cells
            continue
        rows.append(cells)
    if header is None:
        return [], []
    return header, rows


def column_indexes(header):
    """Petakan nama kolom ke indeksnya; kolom yang tidak dikenal pakai cadangan."""
    found = {}
    for position, cell in enumerate(header or []):
        name = cell.strip().strip("`*_ ").lower()
        for key, aliases in COLUMN_ALIASES.items():
            if key in found:
                continue
            if any(name.startswith(alias) for alias in aliases):
                found[key] = position
    for key, position in DEFAULT_COLUMNS.items():
        found.setdefault(key, position)
    return found


def row_fields(header, cells):
    indexes = column_indexes(header)

    def cell(key):
        position = indexes.get(key, -1)
        if position < 0 or position >= len(cells):
            return ""
        return cells[position]

    return {
        "klaim": cell("klaim"),
        "sumber": cell("sumber"),
        "tanggal": cell("tanggal"),
        "keyakinan": cell("keyakinan"),
    }


def clean(value):
    return (value or "").strip().strip("`*_ ")


def missing_value(value):
    cleaned = clean(value)
    return cleaned in EMPTY_VALUES or "<" in cleaned


def parse_date(value):
    cleaned = clean(value)
    if not cleaned or "<" in cleaned:
        return None
    try:
        return dt.date.fromisoformat(cleaned)
    except (TypeError, ValueError):
        return None


def trim(text, limit):
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


# --------------------------------------------------------------------- audit


def audit_row(row, today, max_age):
    """Kembalikan daftar alasan baris ditandai."""
    reasons = []
    if clean(row["keyakinan"]).upper() == "U":
        reasons.append("U")
    if missing_value(row["sumber"]):
        reasons.append("tanpa sumber")
    checked = parse_date(row["tanggal"])
    if checked is None:
        reasons.append("tanpa tanggal")
    else:
        age = (today - checked).days
        if age > max_age:
            reasons.append("kedaluwarsa (%d hari)" % age)
    return reasons


def suggestion(row):
    """Usulan cara memeriksa ulang satu baris yang ditandai."""
    source = clean(row["sumber"])
    if missing_value(source):
        return (
            'belum ada sumber: cari URL sumber primer untuk klaim "%s" '
            "atau tulis perintah probe yang membuktikannya" % trim(row["klaim"], 60)
        )
    if source.startswith(("http://", "https://")):
        return "buka ulang %s lalu perbarui tanggal dan versi" % source
    return "jalankan ulang probe: %s" % source


def read_skill_md(skill_md):
    try:
        with open(skill_md, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        print("WARNING tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
        return None


def cmd_audit(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    if args.max_age < 0:
        print("ERROR --max-age tidak boleh negatif", file=sys.stderr)
        return 2

    today = dt.date.today()
    rows_total = 0
    flagged_total = 0
    counts = {"U": 0, "tanpa sumber": 0, "tanpa tanggal": 0, "kedaluwarsa": 0}
    skill_total = 0

    print("== Pustaka %s" % library)
    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir) or not os.path.isfile(skill_md):
            continue
        skill_total += 1
        print("")
        print("== %s" % entry)

        text = read_skill_md(skill_md)
        if text is None:
            continue
        header, rows = parse_table(text)
        if header is None:
            print("   (bagian '## Sumber' tidak ada)")
            continue
        if not rows:
            print("   (tabel '## Sumber' kosong)")
            continue

        for cells in rows:
            rows_total += 1
            row = row_fields(header, cells)
            reasons = audit_row(row, today, args.max_age)
            if not reasons:
                continue
            flagged_total += 1
            if "U" in reasons:
                counts["U"] += 1
            if "tanpa sumber" in reasons:
                counts["tanpa sumber"] += 1
            if "tanpa tanggal" in reasons:
                counts["tanpa tanggal"] += 1
            if any(reason.startswith("kedaluwarsa") for reason in reasons):
                counts["kedaluwarsa"] += 1
            print("   [%s] %s" % (", ".join(reasons), trim(row["klaim"], TRIM_CLAIM) or "(tanpa klaim)"))
            print(
                "      sumber: %s | tanggal: %s | keyakinan: %s"
                % (
                    clean(row["sumber"]) or "-",
                    clean(row["tanggal"]) or "-",
                    clean(row["keyakinan"]) or "-",
                )
            )
            print("      usulan: %s" % suggestion(row))

    if not skill_total:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | baris: %d | ditandai: %d | U: %d | tanpa sumber: %d | "
        "tanpa tanggal: %d | kedaluwarsa: %d"
        % (
            skill_total,
            rows_total,
            flagged_total,
            counts["U"],
            counts["tanpa sumber"],
            counts["tanpa tanggal"],
            counts["kedaluwarsa"],
        )
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Audit tabel ## Sumber semua Skill dalam satu direktori pustaka."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--max-age",
        type=int,
        default=90,
        help="umur maksimum tanggal sumber, hari (default: 90)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_audit(args)


if __name__ == "__main__":
    sys.exit(main())
