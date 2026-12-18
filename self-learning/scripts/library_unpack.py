#!/usr/bin/env python3
"""Buka kembali arsip pustaka Skill hasil library_pack ke direktori tujuan.

Pemakaian:
    python scripts/library_unpack.py <arsip.zip> <dir-tujuan> [--force]

Skrip membaca manifest.json dari arsip, memeriksa daftar Skill-nya terhadap isi
arsip (setiap Skill punya SKILL.md dan jumlah berkasnya cocok), lalu mengekstrak
SKILL.md, reference/, dan evals/ setiap Skill ke <dir-tujuan>/<nama-direktori>/.

Direktori Skill yang sudah ada di tujuan tidak ditimpa kecuali dengan --force;
tanpa --force tidak ada berkas yang ditulis sama sekali. Berkas arsip hanya
dibaca, tidak diubah. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import json
import os
import shutil
import sys
import zipfile


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# -------------------------------------------------------------------- manifest


def read_manifest(archive):
    """Kembalikan (manifest, masalah) dari manifest.json di arsip."""
    try:
        data = archive.read("manifest.json")
    except KeyError:
        return None, "manifest.json tidak ada di arsip"
    except (OSError, zipfile.BadZipFile) as exc:
        return None, "tidak bisa membaca manifest.json: %s" % exc
    try:
        manifest = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        return None, "manifest.json bukan JSON yang sah: %s" % exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("skills"), list):
        return None, "manifest.json harus objek dengan daftar 'skills'"
    for item in manifest["skills"]:
        if not isinstance(item, dict) or not str(item.get("name") or "").strip():
            return None, "manifest.json memuat entri Skill tanpa 'name'"
        files = item.get("files")
        if not isinstance(files, int) or isinstance(files, bool) or files < 0:
            return None, "manifest.json memuat 'files' yang bukan bilangan bulat"
    return manifest, None


def archive_skills(archive, manifest):
    """Kembalikan ({prefix: [entri]}, masalah) setelah memeriksa isi terhadap manifest."""
    grouped = {}
    for name in archive.namelist():
        if name.endswith("/") or name == "manifest.json":
            continue
        if name.startswith("/") or ".." in name.split("/"):
            return None, "entri arsip tidak aman: %s" % name
        prefix, _, rest = name.partition("/")
        if not rest:
            return None, "berkas di luar direktori Skill: %s" % name
        grouped.setdefault(prefix, []).append(name)

    without_md = sorted(
        prefix for prefix, names in grouped.items()
        if "%s/SKILL.md" % prefix not in names
    )
    if without_md:
        return None, "direktori tanpa SKILL.md di arsip: %s" % ", ".join(without_md)

    if len(grouped) != len(manifest["skills"]):
        return None, "jumlah Skill di manifest (%d) tidak cocok dengan arsip (%d)" % (
            len(manifest["skills"]), len(grouped),
        )
    counts = sorted(len(names) for names in grouped.values())
    manifest_counts = sorted(item["files"] for item in manifest["skills"])
    if counts != manifest_counts:
        return None, "jumlah berkas tiap Skill di arsip tidak cocok dengan manifest"
    return grouped, None


# -------------------------------------------------------------------- perintah


def cmd_unpack(args):
    archive_path = args.archive
    if not os.path.isfile(archive_path):
        print("ERROR arsip tidak ditemukan: %s" % archive_path, file=sys.stderr)
        return 2
    target = args.target
    if os.path.exists(target) and not os.path.isdir(target):
        print("ERROR tujuan bukan direktori: %s" % target, file=sys.stderr)
        return 2

    try:
        archive = zipfile.ZipFile(archive_path)
    except (OSError, zipfile.BadZipFile) as exc:
        print("ERROR tidak bisa membuka arsip %s: %s" % (archive_path, exc), file=sys.stderr)
        return 2

    with archive:
        manifest, error = read_manifest(archive)
        if error:
            print("ERROR " + error, file=sys.stderr)
            return 2
        grouped, error = archive_skills(archive, manifest)
        if error:
            print("ERROR " + error, file=sys.stderr)
            return 2

        print("== Buka arsip %s" % archive_path)
        print(
            "   manifest: %d Skill | dikemas %s"
            % (len(manifest["skills"]), manifest.get("date") or "-")
        )
        print("   tujuan: %s" % target)

        existing = [
            prefix for prefix in sorted(grouped)
            if os.path.exists(os.path.join(target, prefix))
        ]
        if existing and not args.force:
            print("   [GAGAL] direktori Skill sudah ada: %s" % ", ".join(existing))
            print("Tidak ada yang diubah. Pakai --force untuk menimpa.")
            return 2

        total = 0
        try:
            os.makedirs(target, exist_ok=True)
            for prefix in sorted(grouped):
                dest_dir = os.path.join(target, prefix)
                if os.path.isdir(dest_dir):
                    shutil.rmtree(dest_dir)
                elif os.path.exists(dest_dir):
                    os.remove(dest_dir)
                for entry in sorted(grouped[prefix]):
                    rel = entry[len(prefix) + 1:]
                    dest_file = os.path.join(dest_dir, *rel.split("/"))
                    os.makedirs(os.path.dirname(dest_file), exist_ok=True)
                    with archive.open(entry) as source, open(dest_file, "wb") as out:
                        shutil.copyfileobj(source, out)
                    total += 1
                print("   - %s (%d berkas)" % (prefix, len(grouped[prefix])))
        except (OSError, zipfile.BadZipFile) as exc:
            print("ERROR gagal membuka isi arsip: %s" % exc, file=sys.stderr)
            return 1

    print("   Skill: %d | berkas: %d" % (len(grouped), total))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Buka arsip pustaka Skill hasil library_pack ke direktori tujuan."
    )
    parser.add_argument("archive", help="berkas arsip zip hasil library_pack")
    parser.add_argument("target", help="direktori tujuan tempat Skill dipulihkan")
    parser.add_argument(
        "--force",
        action="store_true",
        help="timpa direktori Skill yang sudah ada di tujuan",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_unpack(args)


if __name__ == "__main__":
    sys.exit(main())
