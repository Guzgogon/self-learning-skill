#!/usr/bin/env python3
"""Papan kesehatan pustaka Skill: semua pemeriksaan sekaligus, hanya membaca.

Pemakaian:
    python scripts/library_health.py <dir-pustaka> [--months 6] [--max-age 90] [--file LEDGER]

Untuk setiap Skill di direktori pustaka, skrip menjalankan sekaligus:
  - validasi struktur (ERROR dan WARNING)
  - audit baris ## Sumber (U, tanpa sumber, tanpa tanggal, kedaluwarsa)
  - saran arsip (draft, sumber usang, catatan lama di ledger)
  - pasangan mirip (kandidat gabung / kandidat sempit)
lalu mencetak satu papan per Skill dengan temuan diurutkan dari yang paling
menghambat, dan tiap temuan menyebut aksi yang bisa dijalankan berikutnya.

Skrip ini hanya membaca; tidak mengubah berkas apa pun. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import os
import sys

# Urutan dari yang paling menghambat: validasi dulu, lalu bukti sumber,
# baru saran arsip dan pasangan mirip.
PRIORITIES = {
    "validasi error": 1,
    "validasi warning": 2,
    "sumber tanpa sumber": 3,
    "sumber U": 4,
    "sumber tanpa tanggal": 5,
    "sumber kedaluwarsa": 6,
    "arsip draft": 7,
    "arsip lain": 8,
    "mirip GABUNG": 9,
    "mirip SEMPIT": 10,
}

TRIM_CLAIM = 100


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_sibling("validate_skill")
source_audit = load_sibling("source_audit")
stale_skills = load_sibling("stale_skills")
skill_index = load_sibling("skill_index")
ledger = load_sibling("ledger")


def finding(key, kind, detail, action):
    return {"priority": PRIORITIES[key], "kind": kind, "detail": detail, "action": action}


def trim(text, limit):
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


# -------------------------------------------------------------------- temuan


def validation_findings(skill_dir, text):
    findings = []
    _, _, errors, warnings = validate_skill.validate(skill_dir)
    action = "python scripts/validate_skill.py %s" % skill_dir
    for message in errors:
        findings.append(finding("validasi error", "validasi", message, action))
    for message in warnings:
        findings.append(finding("validasi warning", "validasi", message, action))
    return findings


def source_findings(skill_dir, text, today, max_age):
    findings = []
    header, rows = source_audit.parse_table(text)
    if not header:
        return findings
    action = "python scripts/source_audit.py %s" % skill_dir
    for cells in rows:
        row = source_audit.row_fields(header, cells)
        reasons = source_audit.audit_row(row, today, max_age)
        if not reasons:
            continue
        if "tanpa sumber" in reasons:
            key = "sumber tanpa sumber"
        elif "U" in reasons:
            key = "sumber U"
        elif "tanpa tanggal" in reasons:
            key = "sumber tanpa tanggal"
        else:
            key = "sumber kedaluwarsa"
        detail = "%s [%s] — %s" % (
            trim(row["klaim"], TRIM_CLAIM) or "(tanpa klaim)",
            ", ".join(reasons),
            source_audit.suggestion(row),
        )
        findings.append(finding(key, "sumber", detail, action))
    return findings


def archive_findings(skill_dir, library, text, targets, entries, today, max_age, months):
    findings = []
    for label, detail in stale_skills.audit_skill(
        text, targets, entries, today, max_age, months
    ):
        if label == "draft":
            key = "arsip draft"
            action = "python scripts/promote.py %s bila siap, atau arsipkan" % skill_dir
        else:
            key = "arsip lain"
            action = "python scripts/stale_skills.py %s" % library
        findings.append(finding(key, "arsip", "%s: %s" % (label, detail), action))
    return findings


def similarity_findings(entry_name, library, pairs):
    findings = []
    for pair in pairs:
        first, second = pair["a"]["dir"], pair["b"]["dir"]
        if entry_name not in (first, second):
            continue
        other = pair["b"] if first == entry_name else pair["a"]
        if pair["label"] == "GABUNG":
            key = "mirip GABUNG"
            action = "python scripts/skill_merge.py %s %s --name <nama-baru>" % (
                os.path.join(library, first), os.path.join(library, second),
            )
            detail = "pasangan GABUNG dengan %s (kemiripan %.2f)" % (other["name"], pair["score"])
        else:
            key = "mirip SEMPIT"
            action = "python scripts/skill_index.py %s" % library
            detail = "pasangan SEMPIT dengan %s (kemiripan %.2f); persempit salah satu deskripsi" % (
                other["name"], pair["score"],
            )
        findings.append(finding(key, "mirip", detail, action))
    return findings


def skill_findings(entry_name, skill_dir, text, meta, library, entries, pairs, today,
                   max_age, months):
    meta_name = (meta.get("name") or entry_name).strip()
    findings = []
    findings.extend(validation_findings(skill_dir, text))
    findings.extend(source_findings(skill_dir, text, today, max_age))
    findings.extend(
        archive_findings(
            skill_dir, library, text, {meta_name, entry_name}, entries, today, max_age, months
        )
    )
    findings.extend(similarity_findings(entry_name, library, pairs))
    findings.sort(key=lambda item: (item["priority"], item["detail"]))
    return findings


# -------------------------------------------------------------------- laporan


def print_board(entry_name, findings):
    print("")
    print("== %s" % entry_name)
    if not findings:
        print("   [OK] tidak ada temuan")
        return
    for item in findings:
        print("   [%s] %s" % (item["kind"], item["detail"]))
        print("      aksi: %s" % item["action"])


def cmd_health(args):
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
    skills = skill_index.read_skills(library)
    pairs = skill_index.similar_pairs(skills)

    print("== Pustaka %s (%d Skill)" % (library, len(skills)))
    if not skills:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    skills_with_findings = 0
    total_findings = 0
    for entry_name in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry_name)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir) or not os.path.isfile(skill_md):
            continue
        try:
            with open(skill_md, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print("WARNING tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
            continue
        meta, _, _ = validate_skill.parse_frontmatter(text)
        findings = skill_findings(
            entry_name, skill_dir, text, meta or {}, library, entries, pairs, today,
            args.max_age, args.months,
        )
        print_board(entry_name, findings)
        if findings:
            skills_with_findings += 1
            total_findings += len(findings)

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | dengan temuan: %d | temuan: %d"
        % (len(skills), skills_with_findings, total_findings)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Papan kesehatan pustaka Skill; semua pemeriksaan, hanya membaca."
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
    return cmd_health(args)


if __name__ == "__main__":
    sys.exit(main())
