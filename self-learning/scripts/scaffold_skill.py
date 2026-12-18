#!/usr/bin/env python3
"""Buat kerangka Skill baru yang sudah valid menurut format Agent Skills.

Pemakaian:
    python scripts/scaffold_skill.py <nama> --description "..." [--dir .] [--force] [--dry-run]

Contoh:
    python scripts/scaffold_skill.py memproses-pdf \
        --description "Mengekstrak teks dan tabel dari PDF. Gunakan saat menangani berkas PDF."

Nama dinormalkan ke huruf kecil dan tanda hubung. Hanya stdlib; Python 3.8+.
"""

import argparse
import os
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9-]+$")
RESERVED = ("anthropic", "claude")
MAX_NAME = 64
MAX_DESCRIPTION = 1024

SKILL_TEMPLATE = """---
name: __NAME__
description: __DESCRIPTION__
---

# __TITLE__

## Ringkas

<Apa yang dilakukan skill ini, dalam satu sampai tiga kalimat.>

## Kapan dipakai

<Kondisi yang memicu skill ini. Konkret: jenis berkas, nama tool, gejala error.>

## Prasyarat

<List paket/versi/akses yang harus tersedia sebelum langkah pertama jalan. Tulis cara memasangnya.>

## Langkah

1. <Langkah pertama. Kalau rapuh, tulis perintah persisnya.>
2. <Langkah kedua.>

## Verifikasi

<Cara memastikan hasilnya benar, bukan sekadar selesai. Sertakan perintah pemeriksaan.>

## Gagal dan penanganannya

| Gejala | Penyebab | Tindakan |
|---|---|---|
| <pesan error> | <penyebab> | <perbaikan> |

## Sumber

| Klaim | Sumber | Tanggal | Versi | Keyakinan |
|---|---|---|---|---|
| <klaim> | <URL/sumber primer> | <YYYY-MM-DD> | <versi> | <A/B/C/U> |

Status: draft
"""

EVALS_TEMPLATE = """[
  {
    "skills": ["__NAME__"],
    "query": "<permintaan user yang seharusnya memicu skill ini>",
    "files": [],
    "expected_behavior": [
      "<hasil yang harus terlihat>",
      "<hal yang tidak boleh dilakukan>"
    ]
  }
]
"""


def slugify(raw):
    slug = raw.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Buat kerangka Skill baru yang valid.")
    parser.add_argument("name", help="nama skill (huruf kecil, angka, tanda hubung)")
    parser.add_argument("--description", required=True, help="deskripsi: apa + kapan dipakai")
    parser.add_argument("--title", help="judul H1 (default: nama dalam Title Case)")
    parser.add_argument("--dir", default=".", help="direktori induk tempat skill dibuat")
    parser.add_argument("--force", action="store_true", help="timpa bila direktori sudah ada")
    parser.add_argument("--dry-run", action="store_true", help="tampilkan rencana tanpa menulis")
    args = parser.parse_args(argv)

    name = slugify(args.name)
    if not name:
        print("ERROR nama kosong setelah dinormalkan", file=sys.stderr)
        return 2
    if len(name) > MAX_NAME:
        print("ERROR nama lebih dari %d karakter" % MAX_NAME, file=sys.stderr)
        return 2
    if not NAME_RE.match(name):
        print("ERROR nama '%s' tidak valid" % name, file=sys.stderr)
        return 2
    for word in RESERVED:
        if word in name:
            print("ERROR nama mengandung kata terlarang '%s'" % word, file=sys.stderr)
            return 2

    description = " ".join(args.description.split())
    if not description:
        print("ERROR deskripsi kosong", file=sys.stderr)
        return 2
    if len(description) > MAX_DESCRIPTION:
        print(
            "ERROR deskripsi %d karakter, maksimum %d" % (len(description), MAX_DESCRIPTION),
            file=sys.stderr,
        )
        return 2

    title = args.title or name.replace("-", " ").title()
    skill_dir = os.path.join(args.dir, name)
    target = os.path.join(skill_dir, "SKILL.md")

    if os.path.exists(target) and not args.force:
        print("ERROR %s sudah ada. Pakai --force untuk menimpa." % target, file=sys.stderr)
        return 2

    skill_md = (
        SKILL_TEMPLATE.replace("__NAME__", name)
        .replace("__DESCRIPTION__", description)
        .replace("__TITLE__", title)
    )
    evals_json = EVALS_TEMPLATE.replace("__NAME__", name)

    planned = [
        target,
        os.path.join(skill_dir, "evals", "evals.json"),
    ]

    if args.dry_run:
        print("Rencana (tidak ada yang ditulis):")
        for path in planned:
            print("  + %s" % path)
        return 0

    try:
        os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(skill_md)
        with open(planned[1], "w", encoding="utf-8") as fh:
            fh.write(evals_json)
    except OSError as exc:
        print("ERROR gagal menulis: %s" % exc, file=sys.stderr)
        return 1

    print("Dibuat: %s" % skill_dir)
    print("  SKILL.md")
    print("  evals/evals.json")
    print("")
    print("Langkah berikutnya:")
    print("  1. Isi bagian <...>; tulis hanya selisih yang tidak sudah jelas bagi model.")
    print("  2. Isi tabel Sumber dengan URL, tanggal, versi, dan label keyakinan.")
    print("  3. python scripts/validate_skill.py %s" % skill_dir)
    print("  4. Uji pada tugas nyata; naikkan status draft -> trial -> stable.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
