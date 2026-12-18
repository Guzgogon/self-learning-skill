#!/usr/bin/env python3
"""Perbaiki tautan relatif rusak di SKILL.md dan reference/ semua Skill.

Pemakaian:
    python scripts/link_fix.py <dir-pustaka> [--check]

Pemeriksaan tautannya memakai `link_check.py`: tautan relatif di `SKILL.md` dan
`reference/` yang menunjuk berkas yang tidak ada atau keluar dari direktori Skill
diperiksa, lalu jalur usulan terdekat dipakai sebagai pengganti. Tautan yang
tidak punya usulan dibiarkan dan dilaporkan. Hanya jalur tautannya yang diganti;
teks tautan, baris lain, dan berkas Skill lain tidak disentuh.

Dengan --check, rencana perubahan hanya dilaporkan dan tidak ada berkas yang
ditulis. Keluar dengan kode 1 bila masih ada tautan yang dibiarkan — atau,
dengan --check, bila ada tautan yang akan diganti atau dibiarkan; 0 bila tidak
ada, 2 bila direktori tidak valid. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


link_check = load_sibling("link_check")


# ------------------------------------------------------------------- perbaikan


def fix_skill(skill_dir, problems, check_only):
    """Ganti tautan yang punya usulan; kembalikan (diganti, dibiarkan, berkas)."""
    by_source = {}
    left = []
    for problem in problems:
        if problem["suggestion"]:
            by_source.setdefault(problem["source"], []).append(problem)
        else:
            left.append(problem)

    replaced = []
    changed_files = []
    for source_rel in sorted(by_source):
        path = os.path.join(skill_dir, *source_rel.split("/"))
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            print("WARNING tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
            left.extend(by_source[source_rel])
            continue

        lines = text.split("\n")
        changed = False
        for problem in by_source[source_rel]:
            index = problem["line"] - 1
            if index < 0 or index >= len(lines):
                left.append(problem)
                continue
            new_target = problem["suggestion"]
            old_target = problem["target"]
            if new_target == old_target:
                left.append(problem)
                continue
            pattern = re.compile(r"\]\(" + re.escape(old_target) + r"\)")
            line = lines[index]
            updated, count = pattern.subn(
                lambda _match: "](%s)" % new_target, line
            )
            if count == 0:
                left.append(problem)
                continue
            if updated != line:
                lines[index] = updated
                changed = True
            replaced.append(
                {
                    "source": source_rel,
                    "line": problem["line"],
                    "old": old_target,
                    "new": new_target,
                }
            )

        if changed:
            changed_files.append(source_rel)
            if not check_only:
                try:
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write("\n".join(lines))
                except OSError as exc:
                    print(
                        "ERROR gagal menulis %s: %s" % (path, exc),
                        file=sys.stderr,
                    )
                    return None, None, None

    return replaced, left, changed_files


# -------------------------------------------------------------------- laporan


def cmd_fix(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    skill_total = 0
    replaced_total = 0
    left_total = 0
    files_total = 0
    rows = []

    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        if not os.path.isdir(skill_dir) or not os.path.isfile(
            os.path.join(skill_dir, "SKILL.md")
        ):
            continue
        skill_total += 1
        _scanned, _links, problems = link_check.check_skill(skill_dir)
        if not problems:
            continue
        replaced, left, changed_files = fix_skill(
            skill_dir, problems, args.check
        )
        if replaced is None:
            return 1
        replaced_total += len(replaced)
        left_total += len(left)
        files_total += len(changed_files)
        if replaced or left:
            rows.append((entry, replaced, left))

    print("== Perbaiki tautan %s (%d Skill)" % (library, skill_total))
    if not skill_total:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0
    if not rows:
        print("   tidak ada tautan bermasalah")

    for entry, replaced, left in rows:
        print("")
        print("== %s" % entry)
        label = "akan diganti" if args.check else "diganti"
        for item in replaced:
            print(
                "   %s: %s:%d -> %s (dulu %s)"
                % (label, item["source"], item["line"], item["new"], item["old"])
            )
        for problem in left:
            print(
                "   dibiarkan: %s:%d -> %s (tanpa usulan)"
                % (problem["source"], problem["line"], problem["target"])
            )

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | %s: %d | dibiarkan: %d | berkas: %d"
        % (
            skill_total,
            "akan diganti" if args.check else "diganti",
            replaced_total,
            left_total,
            files_total,
        )
    )
    if args.check and replaced_total:
        print("   --check: tidak ada berkas yang ditulis")
    if args.check:
        return 1 if (replaced_total or left_total) else 0
    return 1 if left_total else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Perbaiki tautan relatif rusak di SKILL.md dan reference/ sesuai usulan."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana perubahan, tanpa menulis berkas",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_fix(args)


if __name__ == "__main__":
    sys.exit(main())
