#!/usr/bin/env python3
"""Impor catatan dari halaman Markdown bertabel hasil ledger_export.

Pemakaian:
    python scripts/ledger_import.py <berkas.md> [--file LEDGER] [--check]

Skrip membaca satu halaman Markdown bertabel (kolom id, tanggal, keputusan,
target, keyakinan, celah, catatan — sama dengan hasil `ledger_export.py`), lalu
menambahkan tiap barisnya ke ledger sebagai catatan baru dengan id berikutnya.

Baris yang id-nya sudah ada di ledger dilewati. Sel `-` dibaca sebagai kosong,
dan `\\|` dibaca sebagai tanda pipa.

Dengan --check, hanya rencana yang dilaporkan dan ledger tidak ditulis. Tanpa
baris yang ditambahkan, ledger tidak disentuh.

Tabel yang tidak sah, baris yang kolomnya bukan tujuh, berkas yang tidak ada,
atau ledger yang tidak ada digagalkan dengan kode keluar 2. Ledger yang gagal
ditulis kode keluar 1. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import re
import sys

COLUMNS = ("id", "tanggal", "keputusan", "target", "keyakinan", "celah", "catatan")
SEPARATOR_RE = re.compile(r"^:?-{1,}:?$")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- membaca


def split_row(line):
    """Pecah baris tabel Markdown jadi sel; pipa di-escape tidak memecah sel."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells = []
    current = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text) and text[index + 1] == "|":
            current.append("|")
            index += 2
            continue
        if char == "|":
            cells.append("".join(current).strip())
            current = []
            index += 1
            continue
        current.append(char)
        index += 1
    cells.append("".join(current).strip())
    return cells


def value_of(cell):
    return "" if cell == "-" else cell


def find_table(lines):
    """Kembalikan (baris data [(nomor, sel)], pesan galat)."""
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = split_row(stripped)
        if [cell.lower() for cell in cells] != [c.lower() for c in COLUMNS]:
            continue

        sep_index = None
        for number in range(index + 1, len(lines)):
            if lines[number].strip():
                sep_index = number
                break
        if sep_index is None:
            return None, "baris pemisah tidak ada"
        sep_cells = split_row(lines[sep_index])
        if len(sep_cells) != len(COLUMNS) or not all(
            SEPARATOR_RE.match(cell) for cell in sep_cells
        ):
            return None, "baris pemisah tidak sah"

        rows = []
        for number in range(sep_index + 1, len(lines)):
            text = lines[number].strip()
            if not text or not text.startswith("|"):
                break
            rows.append((number + 1, split_row(text)))
        return rows, None
    return None, "baris kolom tidak ditemukan"


# -------------------------------------------------------------------- impor


def cmd_import(args):
    source = args.page
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2
    if not os.path.isfile(source):
        print("ERROR berkas tidak ditemukan: %s" % source, file=sys.stderr)
        return 2
    try:
        with open(source, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR gagal membaca %s: %s" % (source, exc), file=sys.stderr)
        return 2

    rows, problem = find_table(text.split("\n"))
    if problem:
        print(
            "ERROR tabel tidak sah di %s: %s" % (source, problem),
            file=sys.stderr,
        )
        return 2

    entries = ledger.read_entries(path)
    taken = set()
    for entry in entries:
        if isinstance(entry, dict) and entry.get("id") is not None:
            taken.add(str(entry.get("id")))

    next_id = ledger.next_id([e for e in entries if isinstance(e, dict)])
    added = []
    skipped = []
    for number, cells in rows:
        if len(cells) < len(COLUMNS):
            print(
                "ERROR baris %d kolomnya kurang: %d kolom" % (number, len(cells)),
                file=sys.stderr,
            )
            return 2
        if len(cells) > len(COLUMNS):
            print(
                "ERROR baris %d kolomnya lebih: %d kolom" % (number, len(cells)),
                file=sys.stderr,
            )
            return 2
        values = [value_of(cell) for cell in cells]
        row_id = values[0]
        if row_id and row_id in taken:
            skipped.append((row_id, number))
            continue
        entry = {
            "v": ledger.LEDGER_VERSION,
            "id": next_id,
            "date": values[1],
            "gap": values[5],
            "decision": values[2],
            "target": values[3],
            "sources": [],
            "confidence": values[4],
            "note": values[6],
            "verified": values[1],
        }
        added.append(entry)
        next_id += 1

    print(
        "== Impor ledger %s dari %s (%d baris)"
        % (path, source, len(rows))
    )
    for entry in added:
        print("   tambah: " + ledger.summarize(entry))
    for row_id, number in skipped:
        print("   lewati: [%s] sudah ada di ledger (baris %d)" % (row_id, number))
    print("")
    print("== Ringkasan")
    print(
        "   baris: %d | ditambahkan: %d | dilewati: %d"
        % (len(rows), len(added), len(skipped))
    )
    if not added:
        print("   tidak ada yang ditambahkan; berkas tidak disentuh")
        return 0
    if args.check:
        print("   akan ditulis: %s" % path)
        print("   --check: tidak ada berkas yang ditulis")
        return 0
    if not ledger.write_entries(path, entries + added):
        return 1
    print("   ditulis: %s" % path)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Impor catatan dari halaman Markdown bertabel hasil ledger_export."
    )
    parser.add_argument(
        "page", help="berkas Markdown bertabel yang dibaca"
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="hanya laporkan rencana tanpa menulis ledger",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_import(args)


if __name__ == "__main__":
    sys.exit(main())
