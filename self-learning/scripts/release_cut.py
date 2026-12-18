#!/usr/bin/env python3
"""Potong satu rilis: arsip bertanggal dan catatan rilis Markdown-nya.

Pemakaian:
    python scripts/release_cut.py <dir-pustaka> --out-dir <dir-rilis> [--force]

Satu perintah menghasilkan dua berkas di <dir-rilis>:
  - release-<YYYY-MM-DD>.zip — arsip pustaka lewat library_pack.pack_entries
  - release-<YYYY-MM-DD>.md  — catatan rilis lewat release_notes.render_notes,
    membandingkan arsip rilis sebelumnya yang bertanggal lebih awal di direktori
    yang sama dengan pustaka saat ini

Arsip rilis yang sudah ada ditolak kecuali dengan --force. Tanpa arsip
sebelumnya, catatan rilis menyebut semua Skill sebagai baru terhadap
"(rilis pertama)". Berkas Skill asal hanya dibaca, tidak diubah. Hanya stdlib;
Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import os
import re
import sys

RELEASE_RE = re.compile(r"^release-(\d{4}-\d{2}-\d{2})\.zip$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library_pack = load_sibling("library_pack")
library_diff = load_sibling("library_diff")
release_notes = load_sibling("release_notes")


# ------------------------------------------------------------------- tanggal


def previous_archive(out_dir, date_text):
    """Arsip release-<tanggal>.zip paling akhir yang tanggalnya sebelum ini."""
    if not os.path.isdir(out_dir):
        return None
    candidates = []
    for name in os.listdir(out_dir):
        match = RELEASE_RE.match(name)
        if not match or match.group(1) >= date_text:
            continue
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            candidates.append((match.group(1), path))
    if not candidates:
        return None
    candidates.sort()
    return candidates[-1][1]


# -------------------------------------------------------------------- perintah


def cmd_cut(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    date_text = dt.date.today().isoformat()
    out_dir = args.out_dir
    archive_out = os.path.join(out_dir, "release-%s.zip" % date_text)
    notes_out = os.path.join(out_dir, "release-%s.md" % date_text)

    if os.path.exists(archive_out) and not args.force:
        print(
            "ERROR arsip rilis sudah ada: %s. Pakai --force untuk menimpa."
            % archive_out,
            file=sys.stderr,
        )
        return 2

    previous = previous_archive(out_dir, date_text)
    left = {}
    left_label = "(rilis pertama)"
    if previous:
        left, error = library_diff.load_side(previous)
        if error:
            print("ERROR arsip sebelumnya: %s" % error, file=sys.stderr)
            return 2
        left_label = previous

    right = library_diff.load_directory(library)
    only_left, only_right, description_diffs, file_diffs = library_diff.compare(
        left, right
    )
    text = release_notes.render_notes(
        left_label, archive_out, right, only_left, only_right,
        description_diffs, file_diffs,
    )

    print("== Potong rilis %s" % date_text)
    print("   sebelumnya: %s" % (previous or "tidak ada"))

    entries = library_pack.skill_entries(library)
    code = library_pack.pack_entries(library, archive_out, entries, args.force)
    if code != 0:
        return code

    try:
        parent = os.path.dirname(os.path.abspath(notes_out))
        os.makedirs(parent, exist_ok=True)
        with open(notes_out, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (notes_out, exc), file=sys.stderr)
        return 1

    print("   catatan: %s" % notes_out)
    print(
        "   Skill: %d | baru: %d | dihapus: %d | deskripsi: %d | berkas: %d"
        % (
            len(right),
            len(only_right),
            len(only_left),
            len(description_diffs),
            len(file_diffs),
        )
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Potong satu rilis: arsip bertanggal dan catatan rilis Markdown."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument(
        "--out-dir",
        required=True,
        help="direktori untuk release-<tanggal>.zip dan release-<tanggal>.md",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa arsip rilis hari ini yang sudah ada",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_cut(args)


if __name__ == "__main__":
    sys.exit(main())
