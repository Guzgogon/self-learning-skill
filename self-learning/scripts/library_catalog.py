#!/usr/bin/env python3
"""Tulis katalog Markdown semua Skill dalam satu direktori pustaka.

Pemakaian:
    python scripts/library_catalog.py <dir-pustaka> [--out katalog.md]

Halaman Markdown berisi tabel:

    | Nama | Deskripsi | Status | Klaim Sumber |

  - Nama: `name` di frontmatter, atau nama direktori bila tidak ada
  - Deskripsi: `description` dengan spasi dirapikan; pipa di-escape menjadi \\|
  - Status: kata pertama baris `Status:` (atau `-` bila tidak ada)
  - Klaim Sumber: jumlah baris data tabel `## Sumber` (0 bila tidak ada)

Tanpa --out, katalog dicetak ke stdout. Berkas Skill asal hanya dibaca, tidak
diubah. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

STATUS_RE = re.compile(r"^Status:\s*(.+?)\s*$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_sibling("validate_skill")
source_audit = load_sibling("source_audit")


# -------------------------------------------------------------------- membaca


def read_status(text):
    for line in text.splitlines():
        match = STATUS_RE.match(line.strip())
        if not match:
            continue
        return re.split(r"[\s—–]+", match.group(1), 1)[0].strip("`*_ ").lower()
    return ""


def escape_cell(text):
    return " ".join((text or "").split()).replace("|", "\\|")


def catalog_rows(library):
    rows = []
    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir) or not os.path.isfile(skill_md):
            continue
        try:
            with open(skill_md, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            print("WARNING tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
            continue
        meta, _, _ = validate_skill.parse_frontmatter(text)
        meta = meta or {}
        name = (meta.get("name") or entry).strip()
        description = " ".join((meta.get("description") or "").split()) or "-"
        status = read_status(text) or "-"
        header, sumber_rows = source_audit.parse_table(text)
        claims = len(sumber_rows) if header else 0
        rows.append((name, description, status, claims))
    return rows


# -------------------------------------------------------------------- laporan


def render_catalog(rows):
    lines = [
        "# Katalog Skill",
        "",
        "| Nama | Deskripsi | Status | Klaim Sumber |",
        "|---|---|---|---|",
    ]
    for name, description, status, claims in rows:
        lines.append(
            "| %s | %s | %s | %d |"
            % (escape_cell(name), escape_cell(description), escape_cell(status), claims)
        )
    return "\n".join(lines) + "\n"


def cmd_catalog(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    rows = catalog_rows(library)
    if not rows:
        print("tidak ada direktori berisi SKILL.md di sini", file=sys.stderr)
    text = render_catalog(rows)

    if not args.out:
        sys.stdout.write(text)
        return 0

    try:
        parent = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(parent, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (args.out, exc), file=sys.stderr)
        return 1
    print("Katalog: %s (%d Skill)" % (args.out, len(rows)))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Tulis katalog Markdown semua Skill di satu direktori pustaka."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("--out", help="berkas Markdown tujuan (default: stdout)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_catalog(args)


if __name__ == "__main__":
    sys.exit(main())
