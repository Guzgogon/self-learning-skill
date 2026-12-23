#!/usr/bin/env python3
"""Verifikasi beberapa catatan ledger sekaligus.

Pemakaian:
    python scripts/ledger_batch_verify.py (--ids 1,3,5 | --id 1 --id 3)
        [--file LEDGER] [--confidence A|B|C|U] [--note TEKS]
        [--source SUMBER] [--date TANGGAL] [--apply] [--check]

Daftar id dapat diberikan lewat `--ids 1,3,5` (dipisah koma) atau `--id` yang
diulang. Id ganda dalam daftar diproses sekali; urutan id yang diminta dipakai
untuk laporan.

Untuk tiap id, catatan pertama ber-id itu diperbarui seperti `ledger.py verify`:
  - `confidence` diisi nilai `--confidence` (bila tidak diberi, pakai yang lama
    atau `U`);
  - `verified` diisi `--date` atau tanggal hari ini;
  - `note` diisi `--note` yang spasinya dirapikan (bila tidak diberi, pakai
    yang lama);
  - `revisions` bertambah satu;
  - `--source` (boleh lebih dari satu) ditambahkan ke daftar `sources` yang lama
    tanpa menggandakan sumber yang sama.

Bila ada id yang tidak ditemukan, ledger tidak ditulis dan semua id yang hilang
disebut dalam pesan kesalahan. Tanpa `--apply`, hanya rencana yang dilaporkan;
dengan `--apply --check`, juga hanya rencana; dengan `--apply`, ledger ditulis
satu kali tanpa mengubah urutan baris.

Ledger yang tidak ada digagalkan dengan pesan jelas dan kode keluar 2; daftar id
kosong juga kode keluar 2; gagal menulis ledger kode keluar 1. Hanya stdlib;
Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

CONFIDENCE = ("A", "B", "C", "U")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- membaca


def requested_ids(args):
    """Id yang diminta urut masukan, tanpa duplikat dan tanpa entri kosong."""
    raw = []
    if args.ids:
        raw.extend(part.strip() for part in args.ids.split(","))
    for value in args.id:
        raw.append(str(value).strip())
    seen = set()
    wanted = []
    for value in raw:
        if not value or value in seen:
            continue
        seen.add(value)
        wanted.append(value)
    return wanted


def find_entry(entries, entry_id):
    for entry in entries:
        if isinstance(entry, dict) and str(entry.get("id")) == str(entry_id):
            return entry
    return None


def verified_entry(entry, args):
    updated = dict(entry)
    updated["confidence"] = args.confidence or entry.get("confidence", "U")
    updated["verified"] = args.date or ledger.today()
    updated["note"] = (
        " ".join(args.note.split()) if args.note else entry.get("note", "")
    )
    updated["revisions"] = entry.get("revisions", 0) + 1
    if args.source:
        updated["sources"] = list(
            dict.fromkeys(list(entry.get("sources", [])) + args.source)
        )
    return updated


# -------------------------------------------------------------------- laporan


def cmd_batch_verify(args):
    wanted = requested_ids(args)
    if not wanted:
        print(
            "ERROR tidak ada id yang diberikan (pakai --ids atau --id)",
            file=sys.stderr,
        )
        return 2

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    matched = []
    missing = []
    for entry_id in wanted:
        entry = find_entry(entries, entry_id)
        if entry is None:
            missing.append(entry_id)
        else:
            matched.append((entry_id, entry))
    if missing:
        print(
            "ERROR id tidak ditemukan di %s: %s"
            % (path, ", ".join(missing)),
            file=sys.stderr,
        )
        return 2

    print(
        "== Verifikasi batch ledger %s (%d id)" % (path, len(wanted))
    )
    updates = {}
    for entry_id, entry in matched:
        updated = verified_entry(entry, args)
        updates[id(entry)] = updated
        print("   " + ledger.summarize(updated))

    print("")
    print("== Ringkasan")
    print("   id: %d | catatan: %d" % (len(wanted), len(entries)))

    if not args.apply:
        print("   rencana: tidak ada berkas yang ditulis")
        return 0
    if args.check:
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    replaced = [updates.get(id(entry), entry) for entry in entries]
    if not ledger.write_entries(path, replaced):
        return 1
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Verifikasi beberapa catatan ledger sekaligus."
    )
    parser.add_argument(
        "--ids",
        help="daftar id dipisah koma, mis. 1,3,5",
    )
    parser.add_argument(
        "--id",
        action="append",
        default=[],
        help="id catatan yang diverifikasi (boleh diulang)",
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--confidence",
        choices=CONFIDENCE,
        help="keyakinan baru untuk semua catatan",
    )
    parser.add_argument(
        "--note",
        help="catatan hasil verifikasi untuk semua catatan",
    )
    parser.add_argument(
        "--source",
        action="append",
        help="sumber atau probe baru (boleh lebih dari satu)",
    )
    parser.add_argument(
        "--date", help="tanggal verifikasi ISO"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="tulis ledger; tanpa ini hanya rencana",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="dengan --apply: hanya rencana, tanpa menulis ledger",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_batch_verify(args)


if __name__ == "__main__":
    sys.exit(main())
