#!/usr/bin/env python3
"""Saran pengarsipan Skill yang lama dalam satu direktori pustaka.

Pemakaian:
    python scripts/stale_skills.py <dir-pustaka> [--months 6] [--max-age 90] [--file LEDGER]

Untuk setiap Skill di direktori pustaka, skrip hanya membaca dan menandai Skill:
  - berstatus draft yang belum pernah dipromosikan
  - semua klaim di tabel ## Sumber berlabel U atau tanggalnya lewat --max-age hari
  - target-nya tidak punya catatan baru di ledger sejak --months bulan

Setiap Skill yang ditandai diberi usulan: arsipkan atau gabungkan dengan Skill
mirip. Skrip ini tidak memindahkan, menghapus, atau mengubah berkas apa pun.
Hanya stdlib; Python 3.8+.
"""

import argparse
import calendar
import datetime as dt
import importlib.util
import os
import re
import sys

STATUS_RE = re.compile(r"^Status:\s*(.+?)\s*$")

SUGGESTION = (
    "arsipkan (setelah persetujuan user) atau gabungkan dengan Skill mirip; "
    "belum ada berkas yang dipindahkan"
)


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_sibling("validate_skill")
ledger = load_sibling("ledger")
source_audit = load_sibling("source_audit")


# -------------------------------------------------------------------- membaca


def months_before(today, months):
    """Tanggal yang sama, dikurangi sejumlah bulan (hari dijepit ke akhir bulan)."""
    year = today.year
    month = today.month - months
    while month <= 0:
        month += 12
        year -= 1
    day = min(today.day, calendar.monthrange(year, month)[1])
    return dt.date(year, month, day)


def read_status(text):
    for line in text.splitlines():
        match = STATUS_RE.match(line.strip())
        if not match:
            continue
        return re.split(r"[\s—–]+", match.group(1), 1)[0].strip("`*_ ").lower()
    return ""


def meta_of(text):
    meta, _, _ = validate_skill.parse_frontmatter(text)
    return meta or {}


def latest_ledger_date(entries, targets):
    latest = None
    for entry in entries:
        target = str(entry.get("target") or "").strip()
        if target not in targets:
            continue
        parsed = source_audit.parse_date(entry.get("date"))
        if parsed is None:
            parsed = source_audit.parse_date(entry.get("verified"))
        if parsed is None:
            continue
        if latest is None or parsed > latest:
            latest = parsed
    return latest


def stale_sources(text, today, max_age):
    """True bila ada baris Sumber dan semuanya U atau lebih tua dari max_age hari."""
    header, rows = source_audit.parse_table(text)
    if not header or not rows:
        return False
    count = 0
    for cells in rows:
        row = source_audit.row_fields(header, cells)
        count += 1
        if source_audit.clean(row["keyakinan"]).upper() == "U":
            continue
        checked = source_audit.parse_date(row["tanggal"])
        if checked is None or (today - checked).days <= max_age:
            return False
    return count > 0


# -------------------------------------------------------------------- penilaian


def audit_skill(text, targets, entries, today, max_age, months):
    """Kembalikan daftar (label, detail) alasan Skill layak diarsipkan."""
    reasons = []

    if read_status(text) == "draft":
        reasons.append(("draft", "belum pernah dipromosikan"))

    if stale_sources(text, today, max_age):
        header, rows = source_audit.parse_table(text)
        reasons.append(
            ("sumber usang", "semua %d klaim berlabel U atau lewat %d hari" % (len(rows), max_age))
        )

    latest = latest_ledger_date(entries, targets)
    if latest is None:
        reasons.append(("catatan lama", "tidak ada catatan di ledger untuk target ini"))
    elif latest < months_before(today, months):
        reasons.append(
            (
                "catatan lama",
                "tidak ada catatan baru sejak %d bulan (terakhir %s)"
                % (months, latest.isoformat()),
            )
        )
    return reasons


# -------------------------------------------------------------------- laporan


def cmd_audit(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    if args.months < 0:
        print("ERROR --months tidak boleh negatif", file=sys.stderr)
        return 2
    if args.max_age < 0:
        print("ERROR --max-age tidak boleh negatif", file=sys.stderr)
        return 2

    entries = ledger.read_entries(args.file or ledger.default_path())
    today = dt.date.today()
    skill_total = 0
    flagged_total = 0
    counts = {"draft": 0, "sumber usang": 0, "catatan lama": 0}

    print("== Pustaka %s" % library)
    for entry_name in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry_name)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir) or not os.path.isfile(skill_md):
            continue
        skill_total += 1
        try:
            with open(skill_md, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print("WARNING tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
            continue

        meta = meta_of(text)
        name = (meta.get("name") or entry_name).strip()
        reasons = audit_skill(
            text, {name, entry_name}, entries, today, args.max_age, args.months
        )
        if not reasons:
            continue
        flagged_total += 1
        print("")
        print("== %s" % entry_name)
        for label, detail in reasons:
            counts[label] = counts.get(label, 0) + 1
            print("   [%s] %s" % (label, detail))
        print("   usulan: %s" % SUGGESTION)

    if not skill_total:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | ditandai: %d | draft: %d | sumber usang: %d | catatan lama: %d"
        % (
            skill_total,
            flagged_total,
            counts["draft"],
            counts["sumber usang"],
            counts["catatan lama"],
        )
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Saran pengarsipan Skill yang lama; hanya membaca, tidak memindahkan berkas."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--months",
        type=int,
        default=6,
        help="N bulan tanpa catatan baru di ledger (default: 6)",
    )
    parser.add_argument(
        "--max-age",
        type=int,
        default=90,
        help="umur maksimum tanggal sumber, hari (default: 90)",
    )
    parser.add_argument("--file", help="lokasi ledger (default: .learning/ledger.jsonl)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_audit(args)


if __name__ == "__main__":
    sys.exit(main())
