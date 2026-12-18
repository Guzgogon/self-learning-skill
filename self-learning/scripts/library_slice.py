#!/usr/bin/env python3
"""Saring pustaka Skill: kemas hanya Skill terpilih ke satu arsip zip.

Pemakaian:
    python scripts/library_slice.py <dir-pustaka> --out <arsip.zip> \\
        [--name NAMA ...] [--pattern POLA ...] [--force]

Pilihan Skill:
  - daftar nama direktori Skill lewat --name (boleh berulang)
  - pola nama lewat --pattern (fnmatch, tanpa peka huruf besar; boleh berulang)

Nama yang tidak ditemukan dilaporkan tanpa menggagalkan arsip. Pengemasan dan
manifest.json memakai library_pack.pack_entries, jadi isi arsip dan manifest
hanya memuat Skill terpilih. Berkas asal hanya dibaca, tidak diubah. Hanya
stdlib; Python 3.8+.
"""

import argparse
import fnmatch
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


library_pack = load_sibling("library_pack")


def select_entries(entries, names, patterns):
    """Kembalikan (daftar terpilih urut, daftar nama yang tidak ditemukan)."""
    known = set(entries)
    selected = []
    missing = []
    seen_missing = set()
    for name in names:
        if name in known:
            if name not in selected:
                selected.append(name)
        elif name not in seen_missing:
            seen_missing.add(name)
            missing.append(name)
    for entry in entries:
        for pattern in patterns:
            if fnmatch.fnmatchcase(entry.lower(), pattern.lower()):
                if entry not in selected:
                    selected.append(entry)
                break
    selected.sort()
    return selected, missing


def cmd_slice(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    names = list(args.name or [])
    patterns = list(args.pattern or [])
    if not names and not patterns:
        print(
            "ERROR tidak ada Skill yang dipilih: beri --name atau --pattern",
            file=sys.stderr,
        )
        return 2

    entries = library_pack.skill_entries(library)
    selected, missing = select_entries(entries, names, patterns)
    print("== Saring pustaka %s (%d Skill)" % (library, len(entries)))
    print("   terpilih: %d Skill" % len(selected))
    for name in missing:
        print("   tidak ditemukan: %s" % name)
    if not selected:
        print("   tidak ada Skill yang cocok; arsip tidak dibuat")
        return 0
    return library_pack.pack_entries(library, args.out, selected, args.force)


def build_parser():
    parser = argparse.ArgumentParser(
        description="Kemas hanya Skill terpilih (nama atau pola) ke satu arsip zip."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("--out", required=True, help="lokasi berkas arsip zip")
    parser.add_argument(
        "--name",
        action="append",
        help="nama direktori Skill yang dipilih (boleh berulang)",
    )
    parser.add_argument(
        "--pattern",
        action="append",
        help="pola nama direktori Skill (boleh berulang), mis. '*pdf*'",
    )
    parser.add_argument("--force", action="store_true", help="timpa arsip yang sudah ada")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_slice(args)


if __name__ == "__main__":
    sys.exit(main())
