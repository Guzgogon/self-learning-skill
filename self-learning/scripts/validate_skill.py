#!/usr/bin/env python3
"""Validasi struktur Skill sesuai format Agent Skills.

Pemakaian:
    python scripts/validate_skill.py <dir-atau-SKILL.md> [berkas-lain...] [--strict] [--json]

Keluar dengan kode 1 jika ada ERROR, atau jika ada WARNING saat --strict dipakai.
Hanya stdlib; Python 3.8+.
"""

import argparse
import json
import os
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9-]+$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
RESERVED = ("anthropic", "claude")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
BODY_LINE_WARN = 500


def parse_frontmatter(text):
    """Kembalikan (metadata, baris_body, error).

    Parser sengaja minimal: hanya pasangan `key: value` tingkat atas.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines, "frontmatter tidak ditemukan: berkas harus diawali '---' di baris pertama"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, lines, "frontmatter tidak ditutup: tambahkan '---' di baris tersendiri"

    meta = {}
    for raw in lines[1:end]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw[:1] in (" ", "\t"):  # nilai bersarang (list/map) diabaikan
            continue
        if ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return meta, lines[end + 1:], None


def check_name(name):
    problems = []
    if not name:
        problems.append("ERROR frontmatter.name kosong atau tidak ada")
        return problems
    if len(name) > MAX_NAME:
        problems.append("ERROR frontmatter.name lebih dari %d karakter" % MAX_NAME)
    if not NAME_RE.match(name):
        problems.append(
            "ERROR frontmatter.name '%s' harus hanya huruf kecil, angka, dan tanda hubung" % name
        )
    for word in RESERVED:
        if word in name:
            problems.append("ERROR frontmatter.name mengandung kata terlarang '%s'" % word)
    return problems


def check_description(desc):
    problems = []
    if not desc:
        problems.append("ERROR frontmatter.description kosong atau tidak ada")
        return problems
    if len(desc) > MAX_DESCRIPTION:
        problems.append(
            "ERROR frontmatter.description %d karakter, maksimum %d"
            % (len(desc), MAX_DESCRIPTION)
        )
    if "<" in desc and ">" in desc:
        problems.append("ERROR frontmatter.description mengandung tag mirip XML")
    return problems


def check_links(body_lines, skill_dir, warnings):
    seen = set()
    for line in body_lines:
        for href in LINK_RE.findall(line):
            if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            if ":" in href or href.startswith("/"):
                continue
            target = href.split("#", 1)[0]
            if not target or target in seen:
                continue
            seen.add(target)
            path = os.path.join(skill_dir, target)
            if not os.path.exists(path):
                warnings.append("WARNING tautan rusak: %s (dirujuk dari SKILL.md)" % target)


def validate(skill_path):
    """Kembalikan (skill_dir, meta, errors, warnings)."""
    errors, warnings = [], []
    if os.path.isdir(skill_path):
        skill_dir = skill_path
        md = os.path.join(skill_dir, "SKILL.md")
    else:
        md = skill_path
        skill_dir = os.path.dirname(os.path.abspath(md))

    if not os.path.isfile(md):
        errors.append("ERROR SKILL.md tidak ditemukan di %s" % skill_dir)
        return skill_dir, {}, errors, warnings

    try:
        with open(md, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        errors.append("ERROR tidak bisa membaca %s: %s" % (md, exc))
        return skill_dir, {}, errors, warnings

    meta, body_lines, parse_error = parse_frontmatter(text)
    if parse_error:
        errors.append("ERROR %s" % parse_error)
        return skill_dir, {}, errors, warnings

    errors.extend(check_name(meta.get("name", "")))
    errors.extend(check_description(meta.get("description", "")))

    dir_name = os.path.basename(os.path.abspath(skill_dir))
    if meta.get("name") and dir_name != meta["name"]:
        warnings.append(
            "WARNING nama direktori '%s' berbeda dari frontmatter.name '%s' "
            "(Claude Code memakai nama direktori)" % (dir_name, meta["name"])
        )

    body_count = len([l for l in body_lines if l.strip()])
    if body_count > BODY_LINE_WARN:
        warnings.append(
            "WARNING badan SKILL.md %d baris berisi, di atas %d; pindahkan detail ke reference/"
            % (body_count, BODY_LINE_WARN)
        )

    if not any(re.match(r"^#+\s*(sumber|sources|provenance)\b", l, re.IGNORECASE) for l in body_lines):
        warnings.append(
            "WARNING tidak ada bagian '## Sumber': klaim yang tersimpan harus membawa sumber dan tanggal"
        )

    if os.path.isdir(skill_dir) and not os.path.isdir(os.path.join(skill_dir, "evals")):
        warnings.append("WARNING tidak ada evals/: skill belum punya kasus uji yang bisa diulang")

    check_links(body_lines, skill_dir, warnings)
    return skill_dir, meta, errors, warnings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validasi struktur Skill (Agent Skills).")
    parser.add_argument("paths", nargs="+", help="direktori skill atau berkas SKILL.md")
    parser.add_argument("--strict", action="store_true", help="WARNING juga menggagalkan validasi")
    parser.add_argument("--json", action="store_true", help="keluarkan hasil sebagai JSON")
    args = parser.parse_args(argv)

    results = []
    failed = False
    for path in args.paths:
        skill_dir, meta, errors, warnings = validate(path)
        ok = not errors and not (args.strict and warnings)
        failed = failed or not ok
        results.append(
            {
                "path": skill_dir,
                "name": meta.get("name", ""),
                "ok": ok,
                "errors": errors,
                "warnings": warnings,
            }
        )

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for res in results:
            print("== %s" % res["path"])
            if res["name"]:
                print("   name: %s" % res["name"])
            for line in res["errors"]:
                print("   " + line)
            for line in res["warnings"]:
                print("   " + line)
            print("   [%s]" % ("OK" if res["ok"] else "GAGAL"))

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
