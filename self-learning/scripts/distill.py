#!/usr/bin/env python3
"""Saring catatan sesi atau daftar perintah menjadi draf SKILL.md.

Pemakaian:
    python scripts/distill.py <catatan> --name <nama> --description "..." \\
        [--title T] [--dir .] [--force] [--dry-run]

Berkas masukan dibaca per baris:
    langkah: <langkah yang dijalankan>          -> bagian Langkah
    perintah: <perintah yang terbukti berhasil> -> bagian Verifikasi
    gagal: <gejala> | <penyebab> | <tindakan>   -> tabel Gagal dan penanganannya

Baris kosong dan baris berawalan '#' diabaikan. Bila tidak ada satu pun penanda,
setiap baris lain dianggap perintah yang terbukti berhasil (daftar perintah).

Kerangka dibuat lewat scaffold_skill.py, lalu draf diperiksa validate_skill.py.
Keluar dengan kode 1 bila validasi menemukan ERROR. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

MARKER_RE = re.compile(r"^\s*(?:[-*]\s+)?(langkah|perintah|gagal)\s*:\s*(.*)$", re.IGNORECASE)
NUMBERING_RE = re.compile(r"^\d+[.)]\s+")

CELL_EMPTY = "-"


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


scaffold_skill = load_sibling("scaffold_skill")
validate_skill = load_sibling("validate_skill")


# -------------------------------------------------------------------- parsing


def parse_failure(value, number):
    """Pecah 'gejala | penyebab | tindakan'; sel yang kosong diisi '-'."""
    cells = [cell.strip() for cell in value.split("|")]
    if len(cells) > 3:
        return None, (
            "baris %d: 'gagal:' butuh paling banyak tiga kolom (gejala | penyebab | tindakan)"
            % number
        )
    if not cells[0]:
        return None, "baris %d: 'gagal:' tanpa gejala" % number
    while len(cells) < 3:
        cells.append("")
    return tuple(cell or CELL_EMPTY for cell in cells), None


def dedupe(items):
    seen = set()
    unique = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        unique.append(item)
    return unique


def parse_notes(text):
    """Kembalikan (hasil, masalah).

    hasil berisi 'steps', 'commands', 'failures', dan 'mode' ('catatan' bila ada
    penanda, 'perintah' bila semua baris lain dianggap perintah).
    """
    steps = []
    commands = []
    failures = []
    problems = []
    plain = []
    marker_found = False

    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = MARKER_RE.match(raw)
        if not match:
            plain.append(line)
            continue
        marker_found = True
        key = match.group(1).lower()
        value = match.group(2).strip()
        if not value:
            problems.append("baris %d: '%s:' tanpa isi" % (number, key))
            continue
        if key == "langkah":
            steps.append(NUMBERING_RE.sub("", value))
        elif key == "perintah":
            commands.append(value)
        else:
            row, problem = parse_failure(value, number)
            if problem:
                problems.append(problem)
            else:
                failures.append(row)

    if marker_found:
        mode = "catatan"
    else:
        mode = "perintah"
        commands = plain

    return (
        {
            "steps": steps,
            "commands": dedupe(commands),
            "failures": failures,
            "mode": mode,
        },
        problems,
    )


# --------------------------------------------------------------- bagian draf


def replace_section(text, heading, body_lines):
    """Ganti isi bagian '## <heading>'; kembalikan (teks_baru, apakah_ditemukan)."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.startswith("## ") and line[3:].strip().lower().startswith(heading.lower()):
            start = index + 1
            break
    if start is None:
        return text, False

    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("## "):
            end = index
            break

    tail = [""] if end < len(lines) else []
    new_lines = lines[:start] + [""] + list(body_lines) + tail + lines[end:]
    trailing = "\n" if text.endswith("\n") else ""
    return "\n".join(new_lines) + trailing, True


def render_steps(steps):
    return ["%d. %s" % (number, step) for number, step in enumerate(steps, 1)]


def render_verification(commands):
    return ["```"] + list(commands) + ["```"]


def render_failures(failures):
    lines = ["| Gejala | Penyebab | Tindakan |", "|---|---|---|"]
    for symptom, cause, action in failures:
        lines.append("| %s | %s | %s |" % (symptom, cause, action))
    return lines


def apply_draft(text, parsed):
    """Isi bagian yang datanya ada; kembalikan (teks, bagian_terisi, masih_kosong)."""
    filled = []
    missing = []
    sections = (
        ("Langkah", render_steps, parsed["steps"]),
        ("Verifikasi", render_verification, parsed["commands"]),
        ("Gagal dan penanganannya", render_failures, parsed["failures"]),
    )
    for heading, render, items in sections:
        if not items:
            missing.append(heading)
            continue
        new_text, found = replace_section(text, heading, render(items))
        if found:
            text = new_text
            filled.append(heading)
        else:
            missing.append(heading)
    return text, filled, missing


# --------------------------------------------------------------------- perintah


def cmd_distill(args):
    try:
        with open(args.notes, encoding="utf-8") as fh:
            notes = fh.read()
    except OSError as exc:
        print("ERROR tidak bisa membaca %s: %s" % (args.notes, exc), file=sys.stderr)
        return 2

    parsed, problems = parse_notes(notes)
    if problems:
        for problem in problems:
            print("ERROR " + problem, file=sys.stderr)
        return 2
    if not (parsed["steps"] or parsed["commands"] or parsed["failures"]):
        print(
            "ERROR tidak ada langkah, perintah, atau kegagalan yang terbaca di %s" % args.notes,
            file=sys.stderr,
        )
        return 2

    scaffold_args = [args.name, "--description", args.description, "--dir", args.dir]
    if args.title:
        scaffold_args += ["--title", args.title]
    if args.force:
        scaffold_args.append("--force")
    if args.dry_run:
        scaffold_args.append("--dry-run")
    code = scaffold_skill.main(scaffold_args)
    if code != 0:
        return code

    name = scaffold_skill.slugify(args.name)
    description = " ".join(args.description.split())
    title = args.title or name.replace("-", " ").title()
    skill_dir = os.path.join(args.dir, name)
    skill_md = os.path.join(skill_dir, "SKILL.md")

    if args.dry_run:
        base = (
            scaffold_skill.SKILL_TEMPLATE.replace("__NAME__", name)
            .replace("__DESCRIPTION__", description)
            .replace("__TITLE__", title)
        )
        draft, filled, missing = apply_draft(base, parsed)
        print("")
        print("Draf %s (belum ditulis):" % skill_md)
        print("")
        print(draft)
        return 0

    try:
        with open(skill_md, encoding="utf-8") as fh:
            base = fh.read()
    except OSError as exc:
        print("ERROR tidak bisa membaca %s: %s" % (skill_md, exc), file=sys.stderr)
        return 1

    draft, filled, missing = apply_draft(base, parsed)
    try:
        with open(skill_md, "w", encoding="utf-8") as fh:
            fh.write(draft)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (skill_md, exc), file=sys.stderr)
        return 1

    print("")
    print("Draf diisi dari %s (%d langkah, %d perintah, %d gagal):"
          % (args.notes, len(parsed["steps"]), len(parsed["commands"]), len(parsed["failures"])))
    print("  terisi: %s" % (", ".join(filled) if filled else "-"))
    if missing:
        print("  masih berisi placeholder: %s" % ", ".join(missing))
    print("Lengkapi Ringkas, Kapan dipakai, Prasyarat, dan Sumber dari hasil riset sebelum dipakai.")
    print("")
    return validate_skill.main([skill_dir])


def build_parser():
    parser = argparse.ArgumentParser(
        description="Saring catatan sesi atau daftar perintah menjadi draf SKILL.md."
    )
    parser.add_argument("notes", help="berkas catatan sesi atau daftar perintah yang berhasil")
    parser.add_argument("--name", required=True, help="nama skill (huruf kecil, angka, tanda hubung)")
    parser.add_argument("--description", required=True, help="deskripsi: apa + kapan dipakai")
    parser.add_argument("--title", help="judul H1 (default: nama dalam Title Case)")
    parser.add_argument("--dir", default=".", help="direktori induk tempat skill dibuat")
    parser.add_argument("--force", action="store_true", help="timpa bila direktori skill sudah ada")
    parser.add_argument("--dry-run", action="store_true", help="tampilkan draf tanpa menulis")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_distill(args)


if __name__ == "__main__":
    sys.exit(main())
