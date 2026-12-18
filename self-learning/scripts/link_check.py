#!/usr/bin/env python3
"""Periksa tautan relatif di SKILL.md dan reference/ setiap Skill di pustaka.

Pemakaian:
    python scripts/link_check.py <dir-pustaka>

Yang diperiksa: semua tautan relatif berbentuk `[teks](tujuan)` di `SKILL.md` dan
berkas di `reference/` setiap Skill (blok kode berpagar dilewati; tautan http(s),
mailto, tel, anchor `#...`, dan path absolut tidak diperiksa).

Tautan dilaporkan bila menunjuk berkas yang tidak ada atau keluar dari direktori
Skill. Untuk tautan yang bermasalah, skrip menyarankan jalur yang mungkin
dimaksud — berkas di dalam direktori Skill yang namanya paling mirip.

Skrip hanya membaca; tidak mengubah berkas apa pun. Keluar dengan kode 1 bila ada
tautan bermasalah, 2 bila direktori tidak valid. Hanya stdlib; Python 3.8+.
"""

import argparse
import difflib
import os
import re
import sys
from urllib.parse import unquote

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "#", "/")
FENCE_PREFIXES = ("```", "~~~")
SUGGEST_THRESHOLD = 0.6


# -------------------------------------------------------------------- membaca


def skill_files(skill_dir):
    """Berkas yang dipindai: SKILL.md lalu semua berkas di reference/."""
    files = []
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if os.path.isfile(skill_md):
        files.append("SKILL.md")
    reference_dir = os.path.join(skill_dir, "reference")
    if os.path.isdir(reference_dir):
        for root, _dirs, filenames in os.walk(reference_dir):
            for filename in sorted(filenames):
                full = os.path.join(root, filename)
                rel = os.path.relpath(full, skill_dir).replace(os.sep, "/")
                files.append(rel)
    files.sort(key=lambda rel: (rel != "SKILL.md", rel))
    return files


def read_text(skill_dir, rel):
    path = os.path.join(skill_dir, *rel.split("/"))
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as exc:
        print("WARNING tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
        return ""


def extract_links(text):
    """Kembalikan daftar (nomor_baris, target) tautan relatif, di luar blok kode."""
    links = []
    in_fence = False
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith(FENCE_PREFIXES):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for target in LINK_RE.findall(line):
            if target.startswith(SKIP_PREFIXES):
                continue
            links.append((number, target))
    return links


# ------------------------------------------------------------------ pemeriksaan


def all_files(skill_dir):
    found = []
    for root, _dirs, filenames in os.walk(skill_dir):
        for filename in sorted(filenames):
            full = os.path.join(root, filename)
            found.append(os.path.relpath(full, skill_dir).replace(os.sep, "/"))
    return sorted(found)


def suggest_target(skill_dir, source_rel, target, files):
    """Saran jalur relatif dari berkas sumber ke berkas yang mungkin dimaksud."""
    wanted_path = target.split("#", 1)[0].replace("\\", "/")
    wanted_name = os.path.basename(wanted_path).lower()
    if not wanted_name:
        return ""
    best = ""
    best_score = 0.0
    for rel in files:
        score = difflib.SequenceMatcher(
            None, wanted_name, os.path.basename(rel).lower()
        ).ratio()
        score = max(
            score,
            difflib.SequenceMatcher(None, wanted_path.lower(), rel.lower()).ratio(),
        )
        if score > best_score:
            best_score = score
            best = rel
    if not best or best_score < SUGGEST_THRESHOLD:
        return ""
    source_dir = os.path.dirname(source_rel)
    start = os.path.join(skill_dir, *source_dir.split("/")) if source_dir else skill_dir
    return os.path.relpath(os.path.join(skill_dir, *best.split("/")), start).replace(
        os.sep, "/"
    )


def check_skill(skill_dir):
    """Kembalikan (jumlah_berkas, jumlah_tautan, daftar masalah)."""
    files = skill_files(skill_dir)
    candidates = all_files(skill_dir)
    links_checked = 0
    problems = []
    for source_rel in files:
        text = read_text(skill_dir, source_rel)
        for line_number, target in extract_links(text):
            links_checked += 1
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            source_dir = os.path.dirname(os.path.join(skill_dir, source_rel))
            joined = os.path.normpath(os.path.join(source_dir, unquote(path_part)))
            rel_to_skill = os.path.relpath(joined, skill_dir)
            outside = rel_to_skill == ".." or rel_to_skill.startswith(".." + os.sep)
            if not outside and os.path.exists(joined):
                continue
            suggestion = suggest_target(skill_dir, source_rel, target, candidates)
            problems.append(
                {
                    "kind": "keluar" if outside else "tidak ada",
                    "source": source_rel,
                    "line": line_number,
                    "target": target,
                    "suggestion": suggestion,
                }
            )
    return len(files), links_checked, problems


# -------------------------------------------------------------------- laporan


def cmd_check(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    skill_total = 0
    file_total = 0
    link_total = 0
    missing_total = 0
    outside_total = 0
    rows = []

    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        if not os.path.isdir(skill_dir) or not os.path.isfile(
            os.path.join(skill_dir, "SKILL.md")
        ):
            continue
        skill_total += 1
        scanned, links_checked, problems = check_skill(skill_dir)
        file_total += scanned
        link_total += links_checked
        for problem in problems:
            if problem["kind"] == "keluar":
                outside_total += 1
            else:
                missing_total += 1
        if problems:
            rows.append((entry, problems))

    print("== Pustaka %s (%d Skill)" % (library, skill_total))
    if not skill_total:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0
    if not rows:
        print("   tidak ada tautan bermasalah")

    for entry, problems in rows:
        print("")
        print("== %s" % entry)
        for problem in problems:
            print(
                "   [%s] %s:%d -> %s"
                % (problem["kind"], problem["source"], problem["line"], problem["target"])
            )
            if problem["suggestion"]:
                print("      usulan: %s" % problem["suggestion"])

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | berkas: %d | tautan: %d | bermasalah: %d | hilang: %d | keluar: %d"
        % (
            skill_total,
            file_total,
            link_total,
            missing_total + outside_total,
            missing_total,
            outside_total,
        )
    )
    return 1 if (missing_total or outside_total) else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Periksa tautan relatif di SKILL.md dan reference/ semua Skill."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_check(args)


if __name__ == "__main__":
    sys.exit(main())
