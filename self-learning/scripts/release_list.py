#!/usr/bin/env python3
"""Daftar arsip rilis bertanggal di satu direktori rilis.

Pemakaian:
    python scripts/release_list.py <dir-rilis>

Yang dicari: berkas `release-<YYYY-MM-DD>.zip` di direktori rilis. Untuk tiap
arsip, urut tanggal, skrip mencetak tanggal, nama arsip, jumlah Skill dan jumlah
berkas dari `manifest.json` di dalamnya, serta ada atau tidaknya berkas catatan
`release-<YYYY-MM-DD>.md` di sebelahnya.

Arsip yang rusak (bukan zip, tanpa manifest.json, atau manifest yang tidak sah)
dilaporkan dengan tanda `[rusak]` dan alasannya, tanpa menggagalkan daftar.
Berkas lain di direktori rilis yang bukan `release-<tanggal>.zip` dilewati.
Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Keluar dengan
kode 2 bila direktori tidak sah, 0 selain itu. Hanya stdlib; Python 3.8+.
"""

import argparse
import json
import os
import re
import sys
import zipfile

RELEASE_RE = re.compile(r"^release-(\d{4}-\d{2}-\d{2})\.zip$")


# -------------------------------------------------------------------- membaca


def read_manifest(path):
    """Kembalikan ((jumlah Skill, jumlah berkas), None) atau (None, alasan rusak)."""
    if not zipfile.is_zipfile(path):
        return None, "bukan arsip zip"
    try:
        with zipfile.ZipFile(path) as archive:
            try:
                raw = archive.read("manifest.json")
            except KeyError:
                return None, "manifest.json tidak ada"
    except (OSError, zipfile.BadZipFile) as exc:
        return None, "tidak bisa membuka arsip: %s" % exc

    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None, "manifest.json tidak sah"
    if not isinstance(data, dict) or not isinstance(data.get("skills"), list):
        return None, "manifest.json tidak memuat daftar skills"

    files = 0
    for item in data["skills"]:
        if not isinstance(item, dict):
            return None, "entri skills bukan objek"
        count = item.get("files")
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            return None, "jumlah berkas tidak sah"
        files += count
    return (len(data["skills"]), files), None


# -------------------------------------------------------------------- laporan


def cmd_list(args):
    directory = args.directory
    if not os.path.isdir(directory):
        print("ERROR bukan direktori: %s" % directory, file=sys.stderr)
        return 2

    entries = []
    for name in sorted(os.listdir(directory)):
        match = RELEASE_RE.match(name)
        if not match:
            continue
        path = os.path.join(directory, name)
        if not os.path.isfile(path):
            continue
        entries.append((match.group(1), name, path))
    entries.sort()

    print("== Daftar rilis %s (%d arsip)" % (directory, len(entries)))
    if not entries:
        print("   tidak ada arsip release-<tanggal>.zip di sini")
        return 0

    broken = 0
    notes_total = 0
    for date_text, name, path in entries:
        notes_ok = os.path.isfile(
            os.path.join(directory, "release-%s.md" % date_text)
        )
        if notes_ok:
            notes_total += 1
        notes_text = "catatan: %s" % ("ada" if notes_ok else "tidak ada")
        result, problem = read_manifest(path)
        if problem:
            broken += 1
            print(
                "   %s  %s  [rusak] %s | %s"
                % (date_text, name, problem, notes_text)
            )
            continue
        skills, files = result
        print(
            "   %s  %s  %d Skill | %d berkas | %s"
            % (date_text, name, skills, files, notes_text)
        )

    print("== Ringkasan")
    print(
        "   arsip: %d | rusak: %d | catatan: %d"
        % (len(entries), broken, notes_total)
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Daftar arsip rilis bertanggal di satu direktori rilis."
    )
    parser.add_argument(
        "directory", help="direktori rilis berisi release-<tanggal>.zip"
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_list(args)


if __name__ == "__main__":
    sys.exit(main())
