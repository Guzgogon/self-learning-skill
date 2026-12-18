#!/usr/bin/env python3
"""Statistik satu direktori pustaka Skill.

Pemakaian:
    python scripts/library_stats.py <dir-pustaka>

Ringkasan yang dicetak:
  - jumlah Skill (anak direktori berisi SKILL.md)
  - jumlah berkas dan baris per bagian: SKILL.md, reference/, evals/
  - sebaran status (kata pertama baris `Status:` di SKILL.md)
  - jumlah klaim tabel `## Sumber` per label keyakinan (A/B/C/U)
  - rata-rata panjang deskripsi di frontmatter

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Keluar dengan
kode 2 bila direktori tidak valid, 0 selain itu. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

SECTIONS = ("SKILL.md", "reference/", "evals/")
CONFIDENCE_LABELS = ("A", "B", "C", "U", "tanpa label")
NO_STATUS = "(tanpa status)"


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library_pack = load_sibling("library_pack")
library_catalog = load_sibling("library_catalog")
source_audit = load_sibling("source_audit")


# -------------------------------------------------------------------- hitungan


def section_of(rel):
    """Bagian untuk path relatif berkas Skill, atau string kosong."""
    if rel == "SKILL.md":
        return "SKILL.md"
    if rel.startswith("reference/"):
        return "reference/"
    if rel.startswith("evals/"):
        return "evals/"
    return ""


def count_lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return len(fh.read().splitlines())
    except OSError as exc:
        print("WARNING tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
        return 0


def read_skill_md(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as exc:
        print("WARNING tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
        return None


# -------------------------------------------------------------------- laporan


def cmd_stats(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    skill_total = 0
    files = {section: 0 for section in SECTIONS}
    lines = {section: 0 for section in SECTIONS}
    status_counts = {}
    confidence = {label: 0 for label in CONFIDENCE_LABELS}
    description_lengths = []

    for entry in library_pack.skill_entries(library):
        skill_total += 1
        skill_dir = os.path.join(library, entry)
        for full, rel in library_pack.collect_files(skill_dir):
            section = section_of(rel)
            if not section:
                continue
            files[section] += 1
            lines[section] += count_lines(full)

        text = read_skill_md(os.path.join(skill_dir, "SKILL.md"))
        if text is None:
            continue
        meta = library_pack.meta_of(text)
        description = " ".join((meta.get("description") or "").split())
        description_lengths.append(len(description))
        status = library_catalog.read_status(text) or NO_STATUS
        status_counts[status] = status_counts.get(status, 0) + 1
        header, rows = source_audit.parse_table(text)
        for cells in rows:
            row = source_audit.row_fields(header, cells)
            label = source_audit.clean(row["keyakinan"]).upper()
            confidence[label if label in ("A", "B", "C", "U") else "tanpa label"] += 1

    print("== Statistik pustaka %s" % library)
    if not skill_total:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    print("   Skill: %d" % skill_total)
    print(
        "   berkas: %d | baris: %d"
        % (sum(files.values()), sum(lines.values()))
    )
    for section in SECTIONS:
        print(
            "   %s: %d berkas | %d baris"
            % (section, files[section], lines[section])
        )
    status_text = " | ".join(
        "%s %d" % (name, count) for name, count in sorted(status_counts.items())
    )
    print("   status: %s" % (status_text or "-"))
    average = (
        sum(description_lengths) / len(description_lengths)
        if description_lengths
        else 0.0
    )
    print("   deskripsi: rata-rata %.0f karakter" % average)
    print(
        "   keyakinan: %s"
        % " | ".join(
            "%s %d" % (label, confidence[label]) for label in CONFIDENCE_LABELS
        )
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Cetak ringkasan statistik satu direktori pustaka Skill."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_stats(args)


if __name__ == "__main__":
    sys.exit(main())
