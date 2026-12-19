#!/usr/bin/env python3
"""Ganti satu teks dengan teks lain di berkas semua Skill dalam satu pustaka.

Pemakaian:
    python scripts/skill_replace.py <dir-pustaka> --from <teks> --to <teks> [--check]

Yang diganti untuk setiap Skill di pustaka hanyalah `SKILL.md`, semua berkas di
`reference/`, dan semua berkas di `evals/` — sama dengan isi arsip
`library_pack.py`. Berkas lain di direktori Skill tidak disentuh.

Tiap berkas yang cocok diganti semua kemunculan teks `--from` menjadi teks `--to`,
lalu dilaporkan per Skill: `diganti: <path-relatif> (<N> penggantian)`. Berkas
yang tidak memuat teks itu tidak ditulis ulang, dan Skill tanpa berkas yang cocok
tidak ditampilkan.

Dengan --check, rencana hanya dilaporkan dan tidak ada berkas yang ditulis. Keluar
dengan kode 1 bila ada yang akan diganti (hanya dengan --check), 0 bila tidak ada
yang diganti atau penggantian selesai, 2 bila masukan tidak sah. Hanya stdlib;
Python 3.8+.
"""

import argparse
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


# -------------------------------------------------------------------- perintah


def cmd_replace(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    if not args.old:
        print("ERROR teks yang dicari tidak boleh kosong", file=sys.stderr)
        return 2

    entries = library_pack.skill_entries(library)
    print("== Ganti teks %s (%d Skill)" % (library, len(entries)))

    skill_rows = 0
    file_total = 0
    count_total = 0
    for entry in entries:
        skill_dir = os.path.join(library, entry)
        rows = []
        for full, rel in library_pack.collect_files(skill_dir):
            try:
                with open(full, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError as exc:
                print(
                    "WARNING tidak bisa membaca %s: %s" % (full, exc),
                    file=sys.stderr,
                )
                continue
            count = text.count(args.old)
            if not count:
                continue
            updated = text.replace(args.old, args.new)
            if updated == text:
                continue
            rows.append((full, rel, count))
            if not args.check:
                try:
                    with open(full, "w", encoding="utf-8") as fh:
                        fh.write(updated)
                except OSError as exc:
                    print(
                        "ERROR gagal menulis %s: %s" % (full, exc),
                        file=sys.stderr,
                    )
                    return 1
            file_total += 1
            count_total += count
        if rows:
            skill_rows += 1
            print("")
            print("== %s" % entry)
            label = "akan diganti" if args.check else "diganti"
            for _full, rel, count in rows:
                print("   %s: %s (%d penggantian)" % (label, rel, count))

    if not skill_rows:
        print("   tidak ada teks yang diganti")

    print("")
    print("== Ringkasan")
    if args.check:
        print(
            "   Skill: %d | berkas: %d | penggantian: %d | akan ditulis: %d"
            % (len(entries), file_total, count_total, file_total)
        )
        if file_total:
            print("   --check: tidak ada berkas yang ditulis")
        return 1 if file_total else 0
    print(
        "   Skill: %d | berkas: %d | penggantian: %d | ditulis: %d"
        % (len(entries), file_total, count_total, file_total)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Ganti satu teks di SKILL.md, reference/, dan evals/ semua Skill."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("--from", dest="old", required=True, help="teks yang dicari")
    parser.add_argument("--to", dest="new", required=True, help="teks pengganti")
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana perubahan, tanpa menulis berkas",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_replace(args)


if __name__ == "__main__":
    sys.exit(main())
