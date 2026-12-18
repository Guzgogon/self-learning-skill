#!/usr/bin/env python3
"""Gabungkan dua Skill yang tumpang tindih menjadi satu draf Skill baru.

Pemakaian:
    python scripts/skill_merge.py <skill-a> <skill-b> --name <nama-baru> \\
        [--dir .] [--force]

Yang digabung:
  - deskripsi kedua Skill, ditambah kalimat pembeda dari kata kunci yang khas
  - bagian Langkah: langkah A lalu langkah B, dinomori ulang berurutan
  - tabel Gagal dan Sumber: baris A lalu baris B, tanpa baris kembar
  - reference/: disalin dari kedua Skill; nama berkas yang bentrok dengan isi
    berbeda disimpan dengan akhiran nama Skill asalnya

Kerangka dibuat lewat scaffold_skill.py, hasilnya diperiksa validate_skill.py.
Kedua direktori Skill asal hanya dibaca, tidak diubah. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import shutil
import sys

STEP_RE = re.compile(r"^\s*\d+[.)]\s+(.*\S)\s*$")

LANGKAH_HEADINGS = ("langkah", "steps")
GAGAL_HEADINGS = ("gagal", "failure")
SUMBER_HEADINGS = ("sumber", "sources", "provenance")

GAGAL_HEADER = ["Gejala", "Penyebab", "Tindakan"]
SUMBER_HEADER = ["Klaim", "Sumber", "Tanggal", "Versi", "Keyakinan"]

# Batas kalimat pembeda: cukup beberapa kata kunci khas, bukan seluruh daftar.
TRIM_SUGGESTION = 6


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


scaffold_skill = load_sibling("scaffold_skill")
validate_skill = load_sibling("validate_skill")
skill_index = load_sibling("skill_index")


# -------------------------------------------------------------------- membaca


def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        print("ERROR tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
        return None


def meta_of(text):
    meta, _, _ = validate_skill.parse_frontmatter(text)
    return meta or {}


def section_lines(text, prefixes):
    """Kembalikan baris isi bagian '## <prefix>' pertama, atau None."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        head = line[3:].strip().lower()
        if any(head.startswith(prefix) for prefix in prefixes):
            start = index + 1
            break
    if start is None:
        return None
    body = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        body.append(line)
    return body


def extract_steps(text):
    lines = section_lines(text, LANGKAH_HEADINGS)
    if lines is None:
        return []
    steps = []
    for line in lines:
        match = STEP_RE.match(line)
        if match:
            steps.append(match.group(1))
    return steps


def extract_table(text, prefixes):
    """Kembalikan (header, rows) tabel di bagian yang diminta, atau (None, [])."""
    lines = section_lines(text, prefixes)
    if lines is None:
        return None, []
    header = None
    rows = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        if header is None:
            header = cells
            continue
        rows.append(cells)
    return header, rows


def merge_rows(*row_lists):
    merged = []
    seen = set()
    for rows in row_lists:
        for row in rows:
            key = tuple(row)
            if key in seen:
                continue
            seen.add(key)
            merged.append(row)
    return merged


# ------------------------------------------------------------------- menggabung


def combined_description(name_a, desc_a, name_b, desc_b):
    """Gabungkan deskripsi kedua Skill lalu tambahkan kalimat pembeda."""
    parts = []
    for desc in (desc_a, desc_b):
        if desc and desc not in parts:
            parts.append(desc)

    keywords_a = skill_index.keywords(name_a.replace("-", " ") + " " + desc_a)
    keywords_b = skill_index.keywords(name_b.replace("-", " ") + " " + desc_b)
    unique = sorted(keywords_a ^ keywords_b)
    if unique:
        clause = "Gunakan saat menangani %s." % ", ".join(unique[:TRIM_SUGGESTION])
    else:
        clause = (
            "Gunakan saat menangani kasus yang sebelumnya ditangani %s dan %s."
            % (name_a, name_b)
        )
    if clause not in parts:
        parts.append(clause)
    return " ".join(" ".join(part.split()) for part in parts)


def format_row(cells):
    return "| %s |" % " | ".join(cells)


def table_body(header, rows):
    return [format_row(header), "|" + "---|" * len(header)] + [format_row(row) for row in rows]


def replace_section(text, prefixes, body_lines):
    """Ganti isi bagian yang cocok dengan prefixes; kembalikan teks baru."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        head = line[3:].strip().lower()
        if any(head.startswith(prefix) for prefix in prefixes):
            start = index + 1
            break
    if start is None:
        return text
    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("#") or lines[index].strip().startswith("Status:"):
            end = index
            break
    tail = [""] if end < len(lines) else []
    new_lines = lines[:start] + [""] + list(body_lines) + tail + lines[end:]
    trailing = "\n" if text.endswith("\n") else ""
    return "\n".join(new_lines) + trailing


def apply_merge(text, steps, gagal, sumber):
    if steps:
        text = replace_section(
            text, LANGKAH_HEADINGS, ["%d. %s" % (number, step) for number, step in enumerate(steps, 1)]
        )
    if gagal[1]:
        text = replace_section(text, GAGAL_HEADINGS, table_body(gagal[0], gagal[1]))
    if sumber[1]:
        text = replace_section(text, SUMBER_HEADINGS, table_body(sumber[0], sumber[1]))
    return text


def copy_references(source_dir, target_dir, source_name, notes):
    """Salin reference/ milik Skill asal; kembalikan jumlah berkas yang disalin."""
    source_ref = os.path.join(source_dir, "reference")
    if not os.path.isdir(source_ref):
        return 0
    copied = 0
    for root, _dirs, filenames in os.walk(source_ref):
        for filename in sorted(filenames):
            source = os.path.join(root, filename)
            rel = os.path.relpath(source, source_ref)
            target = os.path.join(target_dir, "reference", rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if os.path.exists(target):
                with open(source, "rb") as first, open(target, "rb") as second:
                    same = first.read() == second.read()
                if same:
                    continue
                base, extension = os.path.splitext(target)
                target = "%s-%s%s" % (base, source_name, extension)
                notes.append(
                    "reference/%s bentrok; versi '%s' disimpan sebagai %s"
                    % (
                        rel.replace(os.sep, "/"),
                        source_name,
                        os.path.relpath(target, target_dir).replace(os.sep, "/"),
                    )
                )
            shutil.copy2(source, target)
            copied += 1
    return copied


# -------------------------------------------------------------------- perintah


def cmd_merge(args):
    for label, path in (("Skill pertama", args.skill_a), ("Skill kedua", args.skill_b)):
        if not os.path.isdir(path):
            print("ERROR %s bukan direktori: %s" % (label, path), file=sys.stderr)
            return 2
        if not os.path.isfile(os.path.join(path, "SKILL.md")):
            print("ERROR SKILL.md tidak ada di %s" % path, file=sys.stderr)
            return 2
    first_dir = os.path.abspath(args.skill_a)
    second_dir = os.path.abspath(args.skill_b)
    if os.path.realpath(first_dir) == os.path.realpath(second_dir):
        print("ERROR dua direktori Skill yang sama: %s" % first_dir, file=sys.stderr)
        return 2

    text_a = read_text(os.path.join(first_dir, "SKILL.md"))
    text_b = read_text(os.path.join(second_dir, "SKILL.md"))
    if text_a is None or text_b is None:
        return 1

    meta_a = meta_of(text_a)
    meta_b = meta_of(text_b)
    name_a = (meta_a.get("name") or os.path.basename(first_dir)).strip()
    name_b = (meta_b.get("name") or os.path.basename(second_dir)).strip()
    desc_a = " ".join((meta_a.get("description") or "").split())
    desc_b = " ".join((meta_b.get("description") or "").split())
    if not desc_a and not desc_b:
        print("ERROR deskripsi kedua Skill kosong; isi deskripsi dulu", file=sys.stderr)
        return 2

    description = combined_description(name_a, desc_a, name_b, desc_b)
    if len(description) > scaffold_skill.MAX_DESCRIPTION:
        print(
            "ERROR deskripsi gabungan %d karakter, maksimum %d; persingkat deskripsi asal"
            % (len(description), scaffold_skill.MAX_DESCRIPTION),
            file=sys.stderr,
        )
        return 2

    name = scaffold_skill.slugify(args.name)
    if not name:
        print("ERROR nama kosong setelah dinormalkan", file=sys.stderr)
        return 2
    target_dir = os.path.abspath(os.path.join(args.dir, name))
    if os.path.realpath(target_dir) in (os.path.realpath(first_dir), os.path.realpath(second_dir)):
        print(
            "ERROR nama Skill gabungan '%s' sama dengan direktori Skill asal" % name,
            file=sys.stderr,
        )
        return 2

    scaffold_args = [args.name, "--description", description, "--dir", args.dir]
    if args.force:
        scaffold_args.append("--force")
    code = scaffold_skill.main(scaffold_args)
    if code != 0:
        return code

    steps_a = extract_steps(text_a)
    steps_b = extract_steps(text_b)
    steps = steps_a + steps_b

    gagal_header_a, gagal_rows_a = extract_table(text_a, GAGAL_HEADINGS)
    gagal_header_b, gagal_rows_b = extract_table(text_b, GAGAL_HEADINGS)
    gagal = (
        gagal_header_a or gagal_header_b or GAGAL_HEADER,
        merge_rows(gagal_rows_a, gagal_rows_b),
    )

    sumber_header_a, sumber_rows_a = extract_table(text_a, SUMBER_HEADINGS)
    sumber_header_b, sumber_rows_b = extract_table(text_b, SUMBER_HEADINGS)
    sumber = (
        sumber_header_a or sumber_header_b or SUMBER_HEADER,
        merge_rows(sumber_rows_a, sumber_rows_b),
    )

    merged_md = os.path.join(target_dir, "SKILL.md")
    base = read_text(merged_md)
    if base is None:
        return 1
    merged_text = apply_merge(base, steps, gagal, sumber)
    try:
        with open(merged_md, "w", encoding="utf-8") as fh:
            fh.write(merged_text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (merged_md, exc), file=sys.stderr)
        return 1

    notes = []
    copied = copy_references(first_dir, target_dir, name_a, notes)
    copied += copy_references(second_dir, target_dir, name_b, notes)

    print("")
    print("Draf gabungan: %s + %s -> %s" % (name_a, name_b, name))
    print("   langkah: %d (%d + %d)" % (len(steps), len(steps_a), len(steps_b)))
    print(
        "   gagal: %d baris | sumber: %d baris" % (len(gagal[1]), len(sumber[1]))
    )
    print("   reference: %d berkas disalin" % copied)
    for note in notes:
        print("   " + note)
    print("")
    return validate_skill.main([target_dir])


def build_parser():
    parser = argparse.ArgumentParser(
        description="Gabungkan dua Skill yang tumpang tindih menjadi satu draf Skill."
    )
    parser.add_argument("skill_a", help="direktori Skill pertama")
    parser.add_argument("skill_b", help="direktori Skill kedua")
    parser.add_argument("--name", required=True, help="nama Skill gabungan")
    parser.add_argument("--dir", default=".", help="direktori induk tempat Skill gabungan dibuat")
    parser.add_argument("--force", action="store_true", help="timpa bila direktori Skill gabungan sudah ada")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_merge(args)


if __name__ == "__main__":
    sys.exit(main())
