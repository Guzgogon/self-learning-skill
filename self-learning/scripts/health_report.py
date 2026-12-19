#!/usr/bin/env python3
"""Tulis laporan kesehatan pustaka Skill sebagai Markdown.

Pemakaian:
    python scripts/health_report.py <dir-pustaka> [--out laporan.md]
                                    [--months 6] [--max-age 90] [--file LEDGER]

Temuan tiap Skill diambil dari papan kesehatan yang sudah ada (`library_health.py`):
validasi, audit `## Sumber`, saran arsip, dan pasangan mirip, terurut dari yang
paling menghambat, dengan tiap temuan menyebut aksi berikutnya.

Laporan Markdown memuat satu bagian `## <nama-skill>` per Skill (atau
`- [OK] tidak ada temuan`) dan bagian `## Ringkasan` di akhir. Tanpa --out,
laporan dicetak ke stdout; dengan --out, laporan ditulis ke berkas itu dan
direktori induknya dibuat bila belum ada. Berkas Skill asal hanya dibaca; tidak
ada yang diubah. Keluar dengan kode 2 bila masukan tidak sah, 1 bila berkas
tujuan gagal ditulis, 0 selain itu. Hanya stdlib; Python 3.8+.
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


validate_skill = load_sibling("validate_skill")
skill_index = load_sibling("skill_index")
ledger = load_sibling("ledger")
library_health = load_sibling("library_health")


# -------------------------------------------------------------------- membaca


def collect_boards(library, ledger_file, months, max_age):
    """Kembalikan (daftar Skill, daftar (nama, temuan)) untuk laporan."""
    entries = ledger.read_entries(ledger_file or ledger.default_path())
    today = dt.date.today()
    skills = skill_index.read_skills(library)
    pairs = skill_index.similar_pairs(skills)

    boards = []
    for entry_name in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry_name)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir) or not os.path.isfile(skill_md):
            continue
        try:
            with open(skill_md, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print(
                "WARNING tidak bisa membaca %s: %s" % (skill_md, exc),
                file=sys.stderr,
            )
            continue
        meta, _, _ = validate_skill.parse_frontmatter(text)
        findings = library_health.skill_findings(
            entry_name, skill_dir, text, meta or {}, library, entries, pairs,
            today, max_age, months,
        )
        boards.append((entry_name, findings))
    return skills, boards


# -------------------------------------------------------------------- laporan


def render_report(library, skills, boards):
    lines = [
        "# Laporan Kesehatan Pustaka",
        "",
        "Pustaka: %s (%d Skill)" % (library, len(skills)),
        "",
    ]
    if not boards:
        lines += ["tidak ada direktori berisi SKILL.md di sini", ""]

    skills_with_findings = 0
    total_findings = 0
    for entry_name, findings in boards:
        lines += ["## %s" % entry_name, ""]
        if not findings:
            lines.append("- [OK] tidak ada temuan")
        else:
            skills_with_findings += 1
            total_findings += len(findings)
            for item in findings:
                lines.append("- [%s] %s" % (item["kind"], item["detail"]))
                lines.append("  - aksi: %s" % item["action"])
        lines.append("")

    lines += [
        "## Ringkasan",
        "",
        "Skill: %d | dengan temuan: %d | temuan: %d"
        % (len(skills), skills_with_findings, total_findings),
    ]
    return "\n".join(lines) + "\n"


def cmd_report(args):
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

    skills, boards = collect_boards(
        library, args.file, args.months, args.max_age
    )
    text = render_report(library, skills, boards)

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

    total = sum(len(findings) for _name, findings in boards)
    print(
        "Laporan kesehatan: %s (%d Skill | %d temuan)"
        % (args.out, len(skills), total)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Tulis laporan kesehatan pustaka Skill sebagai Markdown."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--out",
        help="berkas Markdown tujuan (default: cetak ke stdout)",
    )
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
    return cmd_report(args)


if __name__ == "__main__":
    sys.exit(main())
