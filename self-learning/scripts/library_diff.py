#!/usr/bin/env python3
"""Bandingkan arsip pustaka Skill dengan direktori pustaka, atau dua arsip.

Pemakaian:
    python scripts/library_diff.py <kiri> <kanan>

Satu sisi bisa berupa direktori pustaka Skill atau arsip zip hasil
`library_pack.py`. Skrip menampilkan:
  - Skill yang hanya ada di sisi kiri atau hanya di sisi kanan
  - Skill yang deskripsinya berbeda, beserta kedua deskripsi
  - berkas yang ditambah, dihapus, atau berubah isinya di Skill yang ada di
    kedua sisi (hanya SKILL.md, reference/, evals/)

Skrip hanya membaca: tidak mengekstrak, menulis, atau mengubah berkas apa pun.
Keluar dengan kode 1 bila ada perbedaan, 0 bila tidak ada, 2 bila masukan tidak
valid. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys
import zipfile

TRIM_DESCRIPTION = 120


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library_pack = load_sibling("library_pack")


def description_of(data):
    meta = library_pack.meta_of(data.decode("utf-8", "replace"))
    return " ".join((meta.get("description") or "").split())


def trim(text):
    text = " ".join((text or "").split())
    if len(text) <= TRIM_DESCRIPTION:
        return text
    return text[: TRIM_DESCRIPTION - 3] + "..."


# -------------------------------------------------------------------- memasok


def load_directory(library):
    skills = {}
    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        if not os.path.isdir(skill_dir) or not os.path.isfile(
            os.path.join(skill_dir, "SKILL.md")
        ):
            continue
        files = {}
        for full, rel in library_pack.collect_files(skill_dir):
            try:
                with open(full, "rb") as fh:
                    files[rel] = fh.read()
            except OSError as exc:
                print("WARNING tidak bisa membaca %s: %s" % (full, exc), file=sys.stderr)
        skills[entry] = {
            "description": description_of(files.get("SKILL.md", b"")),
            "files": files,
        }
    return skills


def load_archive(path):
    skills = {}
    with zipfile.ZipFile(path) as archive:
        grouped = {}
        for name in archive.namelist():
            if name.endswith("/") or name == "manifest.json":
                continue
            prefix, _, rest = name.partition("/")
            if not rest:
                continue
            grouped.setdefault(prefix, {})[rest] = archive.read(name)
    for prefix, files in grouped.items():
        skills[prefix] = {
            "description": description_of(files.get("SKILL.md", b"")),
            "files": files,
        }
    return skills


def load_side(path):
    """Kembalikan (daftar Skill, masalah) untuk satu sisi pembandingan."""
    if os.path.isdir(path):
        return load_directory(path), None
    if not os.path.isfile(path):
        return None, "tidak ditemukan: %s" % path
    if not zipfile.is_zipfile(path):
        return None, "bukan arsip zip: %s" % path
    try:
        return load_archive(path), None
    except (OSError, zipfile.BadZipFile) as exc:
        return None, "tidak bisa membuka arsip %s: %s" % (path, exc)


# -------------------------------------------------------------------- selisih


def compare(left, right):
    only_left = sorted(set(left) - set(right))
    only_right = sorted(set(right) - set(left))
    description_diffs = []
    file_diffs = []
    for prefix in sorted(set(left) & set(right)):
        left_desc = left[prefix]["description"]
        right_desc = right[prefix]["description"]
        if left_desc != right_desc:
            description_diffs.append((prefix, left_desc, right_desc))
        left_files = left[prefix]["files"]
        right_files = right[prefix]["files"]
        added = sorted(set(right_files) - set(left_files))
        removed = sorted(set(left_files) - set(right_files))
        changed = sorted(
            path for path in set(left_files) & set(right_files)
            if left_files[path] != right_files[path]
        )
        if added or removed or changed:
            file_diffs.append((prefix, added, removed, changed))
    return only_left, only_right, description_diffs, file_diffs


# -------------------------------------------------------------------- laporan


def cmd_diff(args):
    left, error = load_side(args.left)
    if error:
        print("ERROR kiri: %s" % error, file=sys.stderr)
        return 2
    right, error = load_side(args.right)
    if error:
        print("ERROR kanan: %s" % error, file=sys.stderr)
        return 2

    only_left, only_right, description_diffs, file_diffs = compare(left, right)

    print("== Bandingkan %s <-> %s" % (args.left, args.right))
    print("   Skill: %d <-> %d" % (len(left), len(right)))

    print("")
    print("== Hanya di %s (%d)" % (args.left, len(only_left)))
    if not only_left:
        print("   tidak ada")
    for prefix in only_left:
        print("   - %s" % prefix)

    print("")
    print("== Hanya di %s (%d)" % (args.right, len(only_right)))
    if not only_right:
        print("   tidak ada")
    for prefix in only_right:
        print("   - %s" % prefix)

    print("")
    print("== Deskripsi berbeda (%d)" % len(description_diffs))
    if not description_diffs:
        print("   tidak ada")
    for prefix, left_desc, right_desc in description_diffs:
        print("   - %s" % prefix)
        print("      kiri : %s" % (trim(left_desc) or "-"))
        print("      kanan: %s" % (trim(right_desc) or "-"))

    print("")
    print("== Berkas berbeda (%d)" % len(file_diffs))
    if not file_diffs:
        print("   tidak ada")
    for prefix, added, removed, changed in file_diffs:
        print("   - %s" % prefix)
        for path in added:
            print("      + %s" % path)
        for path in removed:
            print("      - %s" % path)
        for path in changed:
            print("      ~ %s" % path)

    file_count = sum(
        len(added) + len(removed) + len(changed)
        for _prefix, added, removed, changed in file_diffs
    )
    print("")
    print("== Ringkasan")
    print(
        "   hanya kiri: %d | hanya kanan: %d | deskripsi beda: %d | berkas beda: %d"
        % (len(only_left), len(only_right), len(description_diffs), file_count)
    )
    differences = len(only_left) + len(only_right) + len(description_diffs) + file_count
    return 1 if differences else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Bandingkan arsip pustaka Skill dengan direktori pustaka atau arsip lain."
    )
    parser.add_argument("left", help="sisi kiri: direktori pustaka Skill atau arsip zip")
    parser.add_argument("right", help="sisi kanan: direktori pustaka Skill atau arsip zip")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_diff(args)


if __name__ == "__main__":
    sys.exit(main())
