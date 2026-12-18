#!/usr/bin/env python3
"""Gerbang promosi Skill: periksa syarat, naikkan baris Status, catat di ledger.

Pemakaian:
    python scripts/promote.py <dir-skill> [--file LEDGER] [--cwd DIR]
                              [--timeout DETIK] [--date YYYY-MM-DD]

Syarat yang diperiksa sebelum status dinaikkan (draft -> trial -> stable):
  1. validate_skill --strict: tanpa ERROR dan tanpa WARNING
  2. evals/ dan evals/evals.json ada
  3. run_evals: tidak ada check yang gagal
  4. tabel ## Sumber ada dan terisi

Bila ada penghalang: tidak ada berkas yang diubah, semua penghalang disebut satu
per satu, kode keluar 1. Bila lolos: baris Status di SKILL.md dinaikkan dan satu
entri verifikasi ditambahkan ke ledger; kode keluar 0. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

STATUS_LINE_RE = re.compile(r"^Status:\s*(.+?)\s*$")
SUMBER_RE = re.compile(r"^#+\s*(sumber|sources|provenance)\b", re.IGNORECASE)

# Satu tingkat saja: draft -> trial -> stable; stable tidak dinaikkan lagi.
NEXT_STATUS = {"draft": "trial", "trial": "stable"}
STATUSES = ("draft", "trial", "stable")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_sibling("validate_skill")
run_evals = load_sibling("run_evals")
ledger = load_sibling("ledger")


# ----------------------------------------------------------------- membaca SKILL


def find_status(lines):
    """Kembalikan (indeks_baris, status) dari baris 'Status:' di SKILL.md."""
    for index, line in enumerate(lines):
        match = STATUS_LINE_RE.match(line.strip())
        if not match:
            continue
        raw = match.group(1)
        word = re.split(r"[\s—–]+", raw, 1)[0].strip("`*_ ").lower()
        return index, word
    return None, ""


def sumber_rows(text):
    """Kembalikan baris data tabel ## Sumber, atau None bila bagiannya tidak ada."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if SUMBER_RE.match(line.strip()):
            start = index + 1
            break
    if start is None:
        return None

    rows = []
    seen_header = False
    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("#"):
            break
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(set(cell) <= set("-: ") for cell in cells):
            continue  # baris pemisah tabel
        if not seen_header:
            seen_header = True
            continue  # baris header tabel
        rows.append(cells)
    return rows


def filled_sumber_rows(text):
    """Baris Sumber yang benar-benar terisi: ada kolom sumber dan tanpa placeholder."""
    rows = sumber_rows(text)
    if rows is None:
        return None, []
    filled = [
        row
        for row in rows
        if len(row) >= 2
        and not any("<" in cell for cell in row)
        and row[1]
        and row[1] != "-"
    ]
    return rows, filled


# --------------------------------------------------------------------- gerbang


def eval_checks(skill_dir, cwd, timeout):
    """Jalankan semua kasus eval Skill; kembalikan (dijalankan, gagal, masalah)."""
    evals_file = os.path.join(skill_dir, "evals", "evals.json")
    cases, error = run_evals.load_cases(evals_file)
    if error:
        return 0, 0, ["evals tidak bisa dibaca: %s" % error]

    problems = []
    run_checks = 0
    failed_checks = 0
    for index, case in enumerate(cases, 1):
        result = run_evals.run_case(case, index, skill_dir, cwd, timeout)
        for check in result["checks"]:
            run_checks += 1
            if check["passed"]:
                continue
            failed_checks += 1
            problems.append(
                "check gagal di kasus %d (%s): %s: %s"
                % (index, run_evals.describe(result), check["type"], check["detail"])
            )
    return run_checks, failed_checks, problems


def blockers_for(skill_dir, text, cwd, timeout):
    """Kembalikan (penghalang, jumlah_check_dijalankan)."""
    problems = []
    checks_run = 0

    _, _, errors, warnings = validate_skill.validate(skill_dir)
    for message in errors + warnings:
        problems.append("validasi: %s" % message)

    evals_dir = os.path.join(skill_dir, "evals")
    evals_file = os.path.join(evals_dir, "evals.json")
    if not os.path.isdir(evals_dir):
        problems.append("evals/ tidak ada di %s" % skill_dir)
    elif not os.path.isfile(evals_file):
        problems.append("evals/evals.json tidak ada di %s" % evals_dir)
    else:
        checks_run, _, eval_problems = eval_checks(skill_dir, cwd, timeout)
        problems.extend(eval_problems)

    rows, filled = filled_sumber_rows(text)
    if rows is None:
        problems.append("bagian '## Sumber' tidak ada di SKILL.md")
    elif not filled:
        problems.append("tabel '## Sumber' belum terisi (masih placeholder atau tanpa sumber)")

    return problems, checks_run


# ---------------------------------------------------------------------- ledger


def ledger_entry(name, old_status, new_status, checks_run, date):
    new_decision = "skill" if new_status == "trial" else "patch"
    return {
        "v": 1,
        "date": date,
        "gap": "promosi Skill %s: %s -> %s" % (name, old_status, new_status),
        "decision": new_decision,
        "target": name,
        "sources": [
            "validate_skill.py --strict",
            "run_evals.py: %d check dijalankan, 0 gagal" % checks_run,
        ],
        # A bila ada check mesin yang dijalankan; B bila hanya validasi struktur.
        "confidence": "A" if checks_run else "B",
        "note": "status %s -> %s" % (old_status, new_status),
        "verified": date,
    }


# -------------------------------------------------------------------- perintah


def cmd_promote(args):
    skill_dir = args.skill
    if not os.path.isdir(skill_dir):
        print("ERROR bukan direktori: %s" % skill_dir, file=sys.stderr)
        return 2
    skill_dir = os.path.abspath(skill_dir)
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        print("ERROR SKILL.md tidak ada di %s" % skill_dir, file=sys.stderr)
        return 2
    cwd = args.cwd or os.getcwd()
    if not os.path.isdir(cwd):
        print("ERROR cwd bukan direktori: %s" % cwd, file=sys.stderr)
        return 2

    name = os.path.basename(skill_dir)
    print("== Promosi %s" % name)

    try:
        with open(skill_md, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("ERROR tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
        return 1

    lines = text.splitlines()
    status_index, status = find_status(lines)
    problems, checks_run = blockers_for(skill_dir, text, cwd, args.timeout)

    if status_index is None:
        problems.append("baris 'Status:' tidak ditemukan di SKILL.md")
    elif not status:
        problems.append("baris 'Status:' kosong di SKILL.md")
    elif status not in STATUSES:
        problems.append("status tidak dikenal: '%s' (yang dikenal: %s)" % (status, ", ".join(STATUSES)))

    if problems:
        for problem in problems:
            print("   [GAGAL] %s" % problem)
        print("Tidak ada yang diubah.")
        return 1

    if status == "stable":
        print("   status: stable")
        print("Tidak ada yang dinaikkan: Skill sudah stable.")
        return 0

    new_status = NEXT_STATUS[status]

    date = args.date or ledger.today()
    ledger_path = args.file or ledger.default_path()
    entries = ledger.read_entries(ledger_path)
    entry = ledger_entry(name, status, new_status, checks_run, date)
    entry["id"] = ledger.next_id(entries)
    if not ledger.append_entry(ledger_path, entry):
        return 1

    lines[status_index] = "Status: %s" % new_status
    trailing = "\n" if text.endswith("\n") else ""
    try:
        with open(skill_md, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + trailing)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (skill_md, exc), file=sys.stderr)
        print("Entri ledger sudah tercatat; perbaiki berkas lalu jalankan ulang.")
        return 1

    _, filled = filled_sumber_rows(text)
    print("   validasi: lolos (validate_skill --strict)")
    print("   eval: %d check dijalankan | 0 gagal" % checks_run)
    print("   sumber: %d baris terisi" % len(filled))
    print("   status: %s -> %s" % (status, new_status))
    print("   ledger: [%s] ditambahkan di %s" % (entry["id"], ledger_path))
    print("Dipromosikan: %s %s -> %s" % (name, status, new_status))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Periksa gerbang promosi Skill lalu naikkan baris Status-nya."
    )
    parser.add_argument("skill", help="direktori Skill (berisi SKILL.md dan evals/)")
    parser.add_argument("--file", help="lokasi ledger (default: .learning/ledger.jsonl)")
    parser.add_argument("--cwd", default=None, help="direktori kerja untuk perintah eval")
    parser.add_argument(
        "--timeout",
        type=int,
        default=run_evals.DEFAULT_TIMEOUT,
        help="batas waktu satu perintah eval, detik",
    )
    parser.add_argument("--date", help="tanggal ISO untuk entri ledger (default: hari ini)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_promote(args)


if __name__ == "__main__":
    sys.exit(main())
