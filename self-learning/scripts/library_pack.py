#!/usr/bin/env python3
"""Kemas seluruh direktori pustaka Skill menjadi satu berkas arsip zip.

Pemakaian:
    python scripts/library_pack.py <dir-pustaka> --out <arsip.zip> [--force]

Isi arsip:
  - <nama-skill>/SKILL.md, <nama-skill>/reference/..., <nama-skill>/evals/...
    untuk setiap direktori Skill di pustaka (berkas lain tidak ikut)
  - manifest.json berisi daftar Skill dengan nama, deskripsi, dan jumlah berkas,
    serta tanggal kemas

Berkas asal hanya dibaca, tidak diubah. Arsip yang sudah ada tidak ditimpa
kecuali dengan --force. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import json
import os
import sys
import zipfile

# Bagian direktori Skill yang dikemas; berkas lain di luar ini tidak ikut.
PACK_ITEMS = ("reference", "evals")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_sibling("validate_skill")


# --------------------------------------------------------------------- kemas


def skill_entries(library):
    """Kembalikan nama direktori Skill di pustaka, urut abjad."""
    entries = []
    for entry in sorted(os.listdir(library)):
        skill_dir = os.path.join(library, entry)
        if os.path.isdir(skill_dir) and os.path.isfile(os.path.join(skill_dir, "SKILL.md")):
            entries.append(entry)
    return entries


def collect_files(skill_dir):
    """Kembalikan daftar (path absolut, path relatif bergaris miring depan)."""
    files = []
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if os.path.isfile(skill_md):
        files.append((skill_md, "SKILL.md"))
    for item in PACK_ITEMS:
        base = os.path.join(skill_dir, item)
        if not os.path.isdir(base):
            continue
        for root, _dirs, filenames in os.walk(base):
            for filename in sorted(filenames):
                full = os.path.join(root, filename)
                rel = os.path.relpath(full, skill_dir).replace(os.sep, "/")
                files.append((full, rel))
    files.sort(key=lambda pair: pair[1])
    return files


def meta_of(text):
    meta, _, _ = validate_skill.parse_frontmatter(text)
    return meta or {}


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


# -------------------------------------------------------------------- perintah


def pack_entries(library, out, entries, force=False):
    """Kemas daftar direktori Skill terpilih ke arsip zip; kembalikan kode keluar."""
    if os.path.isdir(out):
        print("ERROR arsip tidak boleh berupa direktori: %s" % out, file=sys.stderr)
        return 2
    if os.path.exists(out) and not force:
        print(
            "ERROR arsip sudah ada: %s. Pakai --force untuk menimpa." % out,
            file=sys.stderr,
        )
        return 2

    entries = list(entries)
    print("== Kemas pustaka %s" % library)
    if not entries:
        print("   tidak ada direktori berisi SKILL.md di sini")
        return 0

    manifest = {"v": 1, "date": dt.date.today().isoformat(), "skills": []}
    tmp = out + ".tmp"
    total_files = 0
    try:
        parent = os.path.dirname(os.path.abspath(out))
        os.makedirs(parent, exist_ok=True)
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as archive:
            for entry in entries:
                skill_dir = os.path.join(library, entry)
                meta = meta_of(read_text(os.path.join(skill_dir, "SKILL.md")))
                name = (meta.get("name") or entry).strip()
                description = " ".join((meta.get("description") or "").split())
                files = collect_files(skill_dir)
                for full, rel in files:
                    archive.write(full, "%s/%s" % (entry, rel))
                manifest["skills"].append(
                    {"name": name, "description": description, "files": len(files)}
                )
                total_files += len(files)
                print("   - %s (%d berkas)" % (entry, len(files)))
            archive.writestr(
                "manifest.json",
                json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            )
        os.replace(tmp, out)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        print("ERROR gagal mengemas %s: %s" % (out, exc), file=sys.stderr)
        return 1

    print("   arsip: %s" % out)
    print(
        "   Skill: %d | berkas: %d | manifest: manifest.json"
        % (len(entries), total_files)
    )
    return 0


def cmd_pack(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    return pack_entries(library, args.out, skill_entries(library), args.force)


def build_parser():
    parser = argparse.ArgumentParser(
        description="Kemas pustaka Skill menjadi satu arsip zip beserta manifest.json."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    parser.add_argument("--out", required=True, help="lokasi berkas arsip zip")
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa arsip yang sudah ada di lokasi --out",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_pack(args)


if __name__ == "__main__":
    sys.exit(main())
